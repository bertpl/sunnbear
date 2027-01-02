"""Release driver for sunnbear.

Run via ``make release VERSION=X.Y.Z``.  In order, the release:

- validates state, including that no built-in artifact is stale
- bumps the version
- stamps the versioned splash, the README badges and the built-in artifact manifests
- finalizes the changelog
- commits and tags
- opens a fresh Unreleased section
- pushes main and the tag atomically

Every precondition runs before the first write, so a failed precondition leaves
the tree as it was.  ``--dry-run`` runs every precondition and stops before the
first write.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from sunnbear._core.artifacts import ArtifactError, ArtifactManifest, ArtifactStore
from sunnbear._core.artifacts.store import UNRELEASED_SUNNBEAR_VERSION_SUFFIX
from sunnbear._core.benchmark.suites.pipeline import (
    DETAILED_RESULTS_DECLARATION_PER_SERIES,
    BenchmarkSuitesBuildDetailsDeclaration,
    load_benchmark_suites_detailed_results,
)
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.core.precomputed_param_tuples import PrecomputedParamTuplesStore
from sunnbear._core.problems.core.stale_recipes import find_stale_recipes
from sunnbear._core.utils.class_origin import is_sunnbear_module

REPO_ROOT = Path(__file__).resolve().parent.parent
PYPROJECT = REPO_ROOT / "pyproject.toml"
CHANGELOG = REPO_ROOT / "CHANGELOG.md"
README = REPO_ROOT / "README.md"
BUILTIN_ARTIFACTS_DIR = REPO_ROOT / "src" / "sunnbear" / "_core" / "artifacts" / "builtin"
PYTHON_VERSIONS_FILE = REPO_ROOT / ".python-versions"
SPLASH_SCRIPT = REPO_ROOT / ".github" / "scripts" / "create_splash.sh"
SPLASH_WITH_VERSION_WEBP = REPO_ROOT / "images" / "splash_with_version.webp"
SPLASH_WITHOUT_VERSION_WEBP = REPO_ROOT / "images" / "_splash_without_version.webp"
SPLASH_FONT = REPO_ROOT / "images" / "splash" / "google_fonts_montserrat_bold.ttf"

PACKAGE_NAME = "sunnbear"
CATEGORIES = ["Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"]
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
UNRELEASED_SECTION_RE = re.compile(r"^## Unreleased\s*$(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
COVERAGE_BADGE_RE = re.compile(r"badge/coverage-[\d.]+%25-[a-z]+")
TESTS_BADGE_RE = re.compile(r"badge/tests-\d+-blue")


# ==================================================================================================
#  helpers
# ==================================================================================================
def run_command(cmd: list[str], **kw: object) -> str:
    """Run a subprocess and return stdout, or exit on failure."""
    # check=False is deliberate: the return code is handled below with
    # richer diagnostics than subprocess's own CalledProcessError.
    result = subprocess.run(cmd, capture_output=True, text=True, check=False, **kw)
    if result.returncode != 0:
        sys.stderr.write(f"\n$ {' '.join(cmd)}\n")
        if result.stdout:
            sys.stderr.write(result.stdout)
        if result.stderr:
            sys.stderr.write(result.stderr)
        raise subprocess.CalledProcessError(result.returncode, cmd)
    return result.stdout


def print_step(n: int, msg: str) -> None:
    """Print a numbered step message."""
    print(f"  [{n:>2}] {msg}")


def fail_with_message(msg: str, code: int = 1) -> None:
    """Print an error and exit."""
    print(f"\nERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def parse_semver(version: str) -> tuple[int, int, int]:
    """Parse and validate a semver string."""
    if not SEMVER_RE.match(version):
        fail_with_message(f"VERSION {version!r} is not in X.Y.Z form")
    major, minor, patch = version.split(".")
    return int(major), int(minor), int(patch)


def read_pyproject_version() -> str:
    """Read the current version from pyproject.toml."""
    text = PYPROJECT.read_text()
    m = re.search(r'(?m)^version\s*=\s*"([^"]+)"', text)
    if not m:
        fail_with_message("Could not find version in pyproject.toml")
    return m.group(1)


def _find_unreleased_section(text: str) -> re.Match[str]:
    """Return the match of the changelog's '## Unreleased' section, whose group 1 is the section body."""
    m = UNRELEASED_SECTION_RE.search(text)
    if not m:
        fail_with_message("no '## Unreleased' section in CHANGELOG.md")
    return m


def read_python_versions() -> list[str]:
    """Read supported Python versions from .python-versions."""
    return [v.strip() for v in PYTHON_VERSIONS_FILE.read_text().split() if v.strip()]


# ==================================================================================================
#  validation steps
# ==================================================================================================
def step_1_check_working_tree() -> None:
    """Validate working tree is on main and clean."""
    print_step(1, "working tree on main and clean")
    branch = run_command(["git", "rev-parse", "--abbrev-ref", "HEAD"]).strip()
    if branch != "main":
        fail_with_message(f"not on main (currently on {branch})")
    porcelain = run_command(["git", "status", "--porcelain"])
    if porcelain.strip():
        fail_with_message("working tree has uncommitted changes:\n" + porcelain)


def step_2_check_in_sync() -> None:
    """Validate main is in sync with origin."""
    print_step(2, "main in sync with origin")
    run_command(["git", "fetch", "origin", "main"])
    local = run_command(["git", "rev-parse", "HEAD"]).strip()
    remote = run_command(["git", "rev-parse", "origin/main"]).strip()
    if local != remote:
        fail_with_message(f"local main ({local[:8]}) does not match origin/main ({remote[:8]})")


def step_3_check_version_upgrade(version: str) -> None:
    """Validate VERSION is not a downgrade.

    Equal-to-current is deliberately valid: pyproject may already carry the
    target version when the release publishes the version the tree already
    declares (development cycles that never bumped in between).
    """
    print_step(3, f"VERSION {version} is not a downgrade")
    new = parse_semver(version)
    current = parse_semver(read_pyproject_version())
    if new < current:
        fail_with_message(f"VERSION {version} is lower than current {'.'.join(str(p) for p in current)}")


def step_4_check_tag_doesnt_exist(version: str) -> None:
    """Validate tag does not exist locally or on origin."""
    print_step(4, f"tag v{version} does not exist (local + remote)")
    tag = f"v{version}"
    if run_command(["git", "tag", "-l", tag]).strip():
        fail_with_message(f"tag {tag} already exists locally")
    if run_command(["git", "ls-remote", "--tags", "origin", tag]).strip():
        fail_with_message(f"tag {tag} already exists on origin")


def step_5_check_pypi_doesnt_have(version: str) -> None:
    """Validate version is not already on PyPI."""
    print_step(5, f"version {version} is not on PyPI")
    url = f"https://pypi.org/pypi/{PACKAGE_NAME}/{version}/json"
    try:
        with urllib.request.urlopen(url, timeout=10):
            fail_with_message(f"version {version} is already published on PyPI")
    except urllib.error.HTTPError as e:
        # 404 = not published yet (the good case); any other status is a check failure.
        if e.code != 404:
            fail_with_message(f"PyPI check returned HTTP {e.code}")
    except urllib.error.URLError as e:
        # HTTPError is a subclass of URLError, so this only catches transport failures
        # (DNS, connection reset, the 10s timeout) — fail cleanly instead of a raw traceback.
        fail_with_message(f"could not reach PyPI to check {version}: {e.reason}")


def step_6_check_classifiers_match() -> None:
    """Validate Python classifiers match .python-versions."""
    print_step(6, "Python classifiers in pyproject.toml match .python-versions")
    versions = read_python_versions()
    text = PYPROJECT.read_text()
    declared = set(re.findall(r'"Programming Language :: Python :: ([\d.]+)"', text))
    expected = set(versions)
    missing = expected - declared
    extra = declared - expected
    if missing or extra:
        fail_with_message(
            f"classifiers do not match .python-versions. "
            f"Missing: {sorted(missing) or 'none'}; "
            f"Extra: {sorted(extra) or 'none'}"
        )


def step_7_check_changelog_has_entries() -> None:
    """Validate Unreleased section has at least one bullet entry."""
    print_step(7, "CHANGELOG.md '## Unreleased' has at least one entry")
    m = _find_unreleased_section(CHANGELOG.read_text())
    if not re.search(r"^- ", m.group(1), re.MULTILINE):
        fail_with_message("'## Unreleased' has no bullet entries")


def step_8_check_stamping_inputs(last_release_version: str) -> None:
    """Validate everything the release commit needs to stamp the README badges, the splash and the artifact manifests.

    A badge that the README no longer carries would otherwise be skipped silently, leaving a stale
    badge in the release. An artifact built since the last release records that release's version
    plus `+dev`; a built-in artifact manifest that still records an older release's version plus
    `+dev` was missed by the release that followed that older one, so the release stops.
    """
    print_step(8, "README badges, splash and artifact manifests are in place for stamping")
    readme = README.read_text()
    for name, badge_re in (("coverage", COVERAGE_BADGE_RE), ("test-count", TESTS_BADGE_RE)):
        n_badges = len(badge_re.findall(readme))
        if n_badges != 1:
            fail_with_message(f"README.md must carry exactly 1 {name} badge to stamp (found {n_badges})")
    if shutil.which("magick") is None:
        fail_with_message("ImageMagick ('magick') is required to stamp the release splash but was not found")
    for path in (SPLASH_SCRIPT, SPLASH_WITHOUT_VERSION_WEBP, SPLASH_FONT):
        if not path.is_file():
            fail_with_message(f"the splash cannot be stamped: {path.relative_to(REPO_ROOT)} is missing")
    try:
        manifest_paths = unreleased_artifact_manifest_paths(last_release_version)
    except ValueError as error:
        fail_with_message(f"the artifact manifests cannot be stamped: {error}")
    else:
        names = ", ".join(path.parent.name for path in manifest_paths) or "none"
        print(f"    artifact manifests to stamp with the release version: {names}")


def step_9_check_artifacts_staleness() -> None:
    """Check that no built-in artifact is stale for the release.

    The precomputed parameter tuples can go stale: they must come from the combinations that the formulas accept now.
    They are checked first, because they determine test problems, so stale ones make the build details stale too. The
    docstring of `find_stale_recipes` describes which changes it detects, and how long it takes.

    The benchmark suites build details can go stale: they must fit the release's test problems and core solver
    configs.

    A consumer of the build details looks up each of their candidates and solver configs in the installed sunnbear, so
    build details that no longer fit the installed sunnbear would break that consumer.

    The detailed results of each series must come from the same run as the build details, and be readable.

    `BenchmarkSuitesBuildDetails.staleness_reasons` reports candidates that differ from the registered ones, and the
    artifact's `from_files` refuses core solver configs other than `DiversityFeatureFactory.solver_ids`;
    `load_benchmark_suites_detailed_results` checks that each series' detailed results record the content hash of the
    shipped build details. Loading
    an artifact downloads its data files, unless the cache holds them.
    """
    print_step(9, "built-in artifacts are not stale")
    shipped_formulas = [
        formula for formula in FormulaRegistry.formulas() if is_sunnbear_module(type(formula).__module__)
    ]
    stale_recipes = find_stale_recipes(shipped_formulas, PrecomputedParamTuplesStore.load())
    if stale_recipes:
        labels = ", ".join(dict.fromkeys(formula.label for formula, _ in stale_recipes))
        fail_with_message(
            f"the precomputed parameter tuples of {len(stale_recipes)} recipes are stale ({labels}); update them with "
            "'make precomputed-data' and commit the changed files"
        )
    rebuild_hint = "rebuild them with 'make benchmark-suites-build-details' and commit the new manifests"
    try:
        build_details = ArtifactStore.load(BenchmarkSuitesBuildDetailsDeclaration)
    except ArtifactError as error:
        fail_with_message(f"the benchmark suites build details cannot be read ({error}); {rebuild_hint}")
    else:
        reasons = build_details.staleness_reasons()
        if reasons:
            fail_with_message(f"the benchmark suites build details are stale ({'; '.join(reasons)}); {rebuild_hint}")
    for series_id in DETAILED_RESULTS_DECLARATION_PER_SERIES:
        try:
            load_benchmark_suites_detailed_results(series_id)
        except ArtifactError as error:
            fail_with_message(f"the detailed results of {series_id} cannot be used ({error}); {rebuild_hint}")


# warn if the number of distinct tests across all CI matrix combos exceeds this multiple of the
# largest single combo's test count
TEST_COUNT_UNION_RATIO_WARN = 1.5

# Gathering the badge metrics waits at most CI_WAIT_TIMEOUT_SEC for the 'Push to Main' run on HEAD,
# re-checking every CI_POLL_INTERVAL_SEC.
CI_WAIT_TIMEOUT_SEC = 25 * 60
CI_POLL_INTERVAL_SEC = 30


@dataclass(frozen=True)
class BadgeMetrics:
    """A BadgeMetrics records the numbers shown on the README coverage and test-count badges for one release.

    `distinct_test_count` is the number of distinct test node-ids across all CI matrix combos.
    """

    coverage_pct: float
    distinct_test_count: int


def _main_ci_run_for(head_sha: str) -> tuple[str, str, str] | None:
    """Return (run_id, status, conclusion) of the latest 'Push to Main' run for `head_sha`.

    Return None if none of the most recent 'Push to Main' runs on main matches `head_sha`.
    `conclusion` is an empty string while the run has not completed.
    """
    out = run_command(
        [
            "gh",
            "run",
            "list",
            "--workflow",
            "push_to_main.yml",
            "--branch",
            "main",
            "--limit",
            "10",
            "--json",
            "databaseId,headSha,status,conclusion",
        ]
    )
    for run in json.loads(out):
        if run["headSha"] == head_sha:
            return str(run["databaseId"]), run["status"], run.get("conclusion") or ""
    return None


def _wait_for_main_ci_run(head_sha: str) -> str:
    """Return the id of a successful 'Push to Main' run for `head_sha`, waiting while that run is running.

    The wait exists because a release often follows a last-minute commit, such as a changelog
    entry, whose CI run has not finished yet; without the wait, the maintainer would have to
    watch that run and rerun the release by hand. The function aborts the release when:

    - no run exists for `head_sha` (the push did not trigger CI)
    - the run concluded without success
    - `CI_WAIT_TIMEOUT_SEC` passes while waiting
    - the run for `head_sha` no longer appears in the run listing while waiting
    """
    head_run = _main_ci_run_for(head_sha)
    if head_run is None:
        fail_with_message(f"no 'Push to Main' run found for HEAD {head_sha[:8]} — did the push trigger CI?")
    deadline = time.monotonic() + CI_WAIT_TIMEOUT_SEC
    is_wait_announced = False
    while True:
        run_id, status, conclusion = head_run
        if status == "completed":
            if conclusion != "success":
                fail_with_message(f"'Push to Main' run for HEAD {head_sha[:8]} concluded '{conclusion}'")
            return run_id
        if not is_wait_announced:
            print(f"       CI for HEAD {head_sha[:8]} is {status} — waiting up to {CI_WAIT_TIMEOUT_SEC // 60} min")
            is_wait_announced = True
        if time.monotonic() >= deadline:
            fail_with_message(f"timed out after {CI_WAIT_TIMEOUT_SEC // 60} min waiting for CI on {head_sha[:8]}")
        time.sleep(CI_POLL_INTERVAL_SEC)
        head_run = _main_ci_run_for(head_sha)
        if head_run is None:
            fail_with_message(f"the 'Push to Main' run for HEAD {head_sha[:8]} disappeared while waiting")


def _fetch_release_metrics() -> dict[str, float]:
    """Download CI's cumulative metrics for the commit being released.

    The numbers come from the CI job that combines the coverage of every test-matrix job, not
    from a local run, so the badges show the same numbers that the CI coverage check used. The
    call blocks while the 'Push to Main' run for HEAD is still running, and aborts the release if
    that run is missing, did not succeed, or is still running after `CI_WAIT_TIMEOUT_SEC`.
    """
    head_sha = run_command(["git", "rev-parse", "HEAD"]).strip()
    run_id = _wait_for_main_ci_run(head_sha)
    with tempfile.TemporaryDirectory() as tmp:
        run_command(["gh", "run", "download", run_id, "--name", "release-metrics", "--dir", tmp])
        return json.loads((Path(tmp) / "metrics.json").read_text())


def step_10_gather_badge_metrics() -> BadgeMetrics:
    """Resolve every badge number, failing the release if any of them cannot be obtained.

    It blocks while the 'Push to Main' run for HEAD is still running, for at most
    `CI_WAIT_TIMEOUT_SEC`.
    """
    print_step(10, "gather badge metrics (CI metrics for HEAD)")
    metrics = _fetch_release_metrics()
    distinct_test_count = int(metrics["test_union"])
    max_combo = int(metrics["test_max"])
    if max_combo and distinct_test_count > TEST_COUNT_UNION_RATIO_WARN * max_combo:
        print(
            f"\nWARNING: cumulative test count ({distinct_test_count}) exceeds "
            f"{TEST_COUNT_UNION_RATIO_WARN}x the largest single combo ({max_combo}). "
            "Node-id mismatches across combos can inflate the union — verify before publishing.\n",
            file=sys.stderr,
        )
    return BadgeMetrics(coverage_pct=float(metrics["coverage_pct"]), distinct_test_count=distinct_test_count)


# ==================================================================================================
#  artifact manifests
# ==================================================================================================
# Saving a built-in data artifact records sunnbear's version as the last release's version plus
# `UNRELEASED_SUNNBEAR_VERSION_SUFFIX`, because the next release's number is not known yet. The release
# commit replaces such versions with the release version. The manifests are read and written through
# `ArtifactManifest`, which owns their JSON format and checks their content hash.


def unreleased_artifact_manifest_paths(last_release_version: str) -> list[Path]:
    """Return the built-in artifact manifests that record sunnbear as `last_release_version` plus the suffix, sorted.

    Raises:
        ValueError: If a manifest records an older release's version plus the suffix: the release after
            that older one should have replaced it.
    """
    expected_version = last_release_version + UNRELEASED_SUNNBEAR_VERSION_SUFFIX
    paths = []
    for path in sorted(BUILTIN_ARTIFACTS_DIR.glob("*/manifest.json")):
        sunnbear_version = ArtifactManifest.from_json(path.read_text()).built_with.get("sunnbear", "")
        if sunnbear_version.endswith(UNRELEASED_SUNNBEAR_VERSION_SUFFIX):
            if sunnbear_version != expected_version:
                raise ValueError(
                    f"the manifest of {path.parent.name} records sunnbear {sunnbear_version}, "
                    f"but an artifact built since release {last_release_version} records {expected_version}"
                )
            paths.append(path)
    return paths


def stamp_artifact_manifests(*, release_version: str, last_release_version: str) -> list[Path]:
    """Record `release_version` as the sunnbear version of every unreleased built-in artifact; return their manifests.

    Manifests of earlier releases keep their version, and no content hash changes: it covers the data
    files only.
    """
    manifest_paths = unreleased_artifact_manifest_paths(last_release_version)
    for path in manifest_paths:
        manifest = ArtifactManifest.from_json(path.read_text())
        stamped = manifest.model_copy(update={"built_with": manifest.built_with | {"sunnbear": release_version}})
        path.write_text(stamped.to_json())
    return manifest_paths


# ==================================================================================================
#  release commit steps
# ==================================================================================================
def step_11_bump_version(version: str) -> None:
    """Set version in pyproject.toml."""
    print_step(11, f"bump version to {version}")
    run_command(["uv", "version", version])


def step_12_lock() -> None:
    """Refresh uv.lock after version bump."""
    print_step(12, "refresh uv.lock")
    run_command(["uv", "lock"])


def step_13_finalize_changelog(version: str) -> None:
    """Move Unreleased entries to a dated version section."""
    print_step(13, f"finalize CHANGELOG.md '## Unreleased' -> '## {version} ({date.today().isoformat()})'")
    text = CHANGELOG.read_text()
    m = _find_unreleased_section(text)
    body = m.group(1)
    new_body_lines: list[str] = []
    lines = body.splitlines(keepends=True)
    i = 0
    while i < len(lines):
        line = lines[i]
        cat_match = re.match(r"^### (\w+)\s*$", line)
        if cat_match and cat_match.group(1) in CATEGORIES:
            j = i + 1
            has_entry = False
            while j < len(lines) and not re.match(r"^### ", lines[j]):
                if lines[j].lstrip().startswith("- "):
                    has_entry = True
                    break
                j += 1
            if has_entry:
                new_body_lines.append(line)
                i += 1
                while i < len(lines) and not re.match(r"^### ", lines[i]):
                    new_body_lines.append(lines[i])
                    i += 1
            else:
                i += 1
                while i < len(lines) and lines[i].strip() == "":
                    i += 1
        else:
            new_body_lines.append(line)
            i += 1
    # separate the finalized section from the next release heading with a blank
    # line; at end of file nothing follows, so a single trailing newline suffices
    tail = text[m.end() :]
    new_body = "".join(new_body_lines).rstrip() + ("\n\n" if tail else "\n")
    new_header = f"## {version} ({date.today().isoformat()})\n"
    text = text[: m.start()] + new_header + new_body + tail
    CHANGELOG.write_text(text)


def _coverage_color(pct: float) -> str:
    """Map a coverage percentage to a shields.io badge color."""
    if pct >= 90:
        return "brightgreen"
    return "yellow" if pct >= 75 else "red"


def refresh_readme_badges(badge_metrics: BadgeMetrics) -> None:
    """Stamp the README coverage + test-count badges."""
    text = README.read_text()
    text = COVERAGE_BADGE_RE.sub(
        f"badge/coverage-{badge_metrics.coverage_pct:.2f}%25-{_coverage_color(badge_metrics.coverage_pct)}",
        text,
    )
    text = TESTS_BADGE_RE.sub(f"badge/tests-{badge_metrics.distinct_test_count}-blue", text)
    README.write_text(text)


def stamp_splash(version: str) -> None:
    """Stamp the release version onto the splash and write it to ``splash_with_version.webp``.

    Run the second stage of ``create_splash.sh`` (the version overlay) on the
    committed ``_splash_without_version.webp``. It requires ImageMagick's ``magick`` on PATH,
    which `step_8_check_stamping_inputs` verifies before the first write.
    """
    # no leading "v": the script prepends it in the annotation
    run_command(["sh", str(SPLASH_SCRIPT), version], cwd=REPO_ROOT)


def step_14_commit_release(version: str, last_release_version: str, badge_metrics: BadgeMetrics) -> None:
    """Refresh README badges, stamp the splash and the artifact manifests, then create the release commit."""
    print_step(14, f"refresh README badges + stamp splash and artifact manifests + commit 'release: {version}'")
    refresh_readme_badges(badge_metrics)
    stamp_splash(version)
    manifest_paths = stamp_artifact_manifests(release_version=version, last_release_version=last_release_version)
    run_command(
        ["git", "add", "pyproject.toml", "uv.lock", "CHANGELOG.md", "README.md", str(SPLASH_WITH_VERSION_WEBP)]
        + [str(path) for path in manifest_paths]
    )
    run_command(["git", "commit", "-m", f"release: {version}"])


def step_15_tag(version: str) -> None:
    """Create the version tag."""
    print_step(15, f"create tag v{version}")
    run_command(["git", "tag", f"v{version}"])


# ==================================================================================================
#  post-release steps
# ==================================================================================================
def step_16_add_unreleased_section() -> None:
    """Add a fresh Unreleased section to the changelog."""
    print_step(16, "add fresh '## Unreleased' section to CHANGELOG.md")
    text = CHANGELOG.read_text()
    # finalizing the changelog has just written a '## <version>' heading, so a first '## ' heading always exists
    first_heading = text.index("\n## ") + 1
    insertion = "## Unreleased\n\n" + "\n".join(f"### {c}\n" for c in CATEGORIES) + "\n"
    text = text[:first_heading] + insertion + text[first_heading:]
    CHANGELOG.write_text(text)


def step_17_commit_next_cycle() -> None:
    """Commit the fresh Unreleased section."""
    print_step(17, "commit 'chore: begin next development cycle'")
    run_command(["git", "add", "CHANGELOG.md"])
    run_command(["git", "commit", "-m", "chore: begin next development cycle"])


def step_18_push(version: str) -> None:
    """Push main and the tag atomically."""
    print_step(18, f"push main + v{version} atomically")
    run_command(["git", "push", "--atomic", "origin", "main", f"refs/tags/v{version}"])


# ==================================================================================================
#  orchestration
# ==================================================================================================
def post_tag_recovery_hint(version: str, also_next_cycle: bool) -> None:
    """Print recovery instructions after a post-tag failure."""
    reset_count = 2 if also_next_cycle else 1
    print(
        f"\nERROR: a post-tag step failed.\n"
        f"Local state: release commit and tag v{version} created, not pushed.\n"
        f"To abort and retry:\n"
        f"  git tag -d v{version}\n"
        f"  git reset --hard HEAD~{reset_count}\n",
        file=sys.stderr,
    )


def main() -> None:
    """Entry point.

    The step that downloads the badge metrics from CI is the last precondition: it runs after
    every quicker check has passed and before the first write.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="X.Y.Z (no leading v)")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        dest="is_dry_run",
        help=(
            "run every precondition, including downloading the badge metrics from CI, then stop before the first write"
        ),
    )
    args = parser.parse_args()
    version = args.version
    parse_semver(version)

    print(f"Releasing {PACKAGE_NAME} v{version}\n")
    # Read the last release's version before the version bump; the stamping-input check and the release commit use
    # that version to find the artifact manifests built since that release.
    last_release_version = read_pyproject_version()

    print("Validation:")
    step_1_check_working_tree()
    step_2_check_in_sync()
    step_3_check_version_upgrade(version)
    step_4_check_tag_doesnt_exist(version)
    step_5_check_pypi_doesnt_have(version)
    step_6_check_classifiers_match()
    step_7_check_changelog_has_entries()
    step_8_check_stamping_inputs(last_release_version)
    step_9_check_artifacts_staleness()
    badge_metrics = step_10_gather_badge_metrics()

    if args.is_dry_run:
        print(
            f"\nDry run: every precondition passed and nothing was written.\n"
            f"  coverage {badge_metrics.coverage_pct:.2f}% | tests {badge_metrics.distinct_test_count}\n"
        )
        return

    print("\nRelease commit:")
    step_11_bump_version(version)
    step_12_lock()
    step_13_finalize_changelog(version)
    step_14_commit_release(version, last_release_version, badge_metrics)
    step_15_tag(version)

    print("\nPost-release:")
    also_next_cycle = False
    try:
        step_16_add_unreleased_section()
        step_17_commit_next_cycle()
        also_next_cycle = True
        step_18_push(version)
    except subprocess.CalledProcessError:
        post_tag_recovery_hint(version, also_next_cycle)
        sys.exit(1)
    except SystemExit:
        post_tag_recovery_hint(version, also_next_cycle)
        raise


if __name__ == "__main__":
    main()
