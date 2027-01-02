"""The release script stops in each of these cases:

- the precomputed parameter tuples are stale;
- the shipped benchmark suites build details cannot be read or are stale;
- a series' detailed results come from another pipeline run than the shipped build details.
"""

import re
from collections.abc import Callable
from types import SimpleNamespace

import pytest

from sunnbear._core.artifacts import ArtifactError, ArtifactStore
from tests.problems.helpers.example_formulas import ExampleCubic


@pytest.fixture(autouse=True)
def stale_recipes(release, monkeypatch) -> list:
    """Return the list of stale recipes that the release script finds, which is empty unless the test adds some."""
    stale_recipes = []
    monkeypatch.setattr(release.PrecomputedParamTuplesStore, "load", lambda: None)
    monkeypatch.setattr(release, "find_stale_recipes", lambda _formulas, _precomputed_param_tuples: stale_recipes)
    return stale_recipes


def test_the_release_stops_on_stale_precomputed_tuples(release, capsys, stale_recipes):
    """Stale tuples stop the release before the build details are read. The error names the formulas of the stale tuples
    and the command that updates the tuples."""
    # --- arrange ----------------------
    formula = ExampleCubic()
    stale_recipes += [(formula, recipe) for recipe in 2 * formula.recipes()]

    # --- act --------------------------
    with pytest.raises(SystemExit):
        release.step_9_check_artifacts_staleness()

    # --- assert -----------------------
    error = capsys.readouterr().err
    assert f"2 recipes are stale ({formula.label})" in error
    assert "make precomputed-data" in error


def _raise_artifact_error() -> SimpleNamespace:
    """Raise an `ArtifactError`, as `ArtifactStore.load` does for build details that this sunnbear cannot read."""
    raise ArtifactError("other core solver configs")


@pytest.mark.parametrize(
    "load_build_details, message",
    [
        (_raise_artifact_error, r"cannot be read \(other core solver configs\)"),
        (
            lambda: SimpleNamespace(staleness_reasons=lambda: ["1 registered candidates are missing"]),
            r"are stale \(1 registered",
        ),
    ],
)
def test_the_release_stops_on_unreadable_or_stale_build_details(
    release, monkeypatch, capsys, load_build_details: Callable[[], SimpleNamespace], message: str
):
    """Build details that cannot be read, and build details with a staleness reason, both stop the release with a hint
    to rebuild them."""
    # --- arrange ----------------------
    monkeypatch.setattr(ArtifactStore, "load", classmethod(lambda cls, declaration_cls: load_build_details()))

    # --- act --------------------------
    with pytest.raises(SystemExit):
        release.step_9_check_artifacts_staleness()

    # --- assert -----------------------
    error = capsys.readouterr().err
    assert re.search(message, error)
    assert "make benchmark-suites-build-details" in error


def test_the_release_goes_on_with_build_details_that_fit(release, monkeypatch):
    """Build details without a staleness reason let the release go on."""
    # --- arrange ----------------------
    build_details = SimpleNamespace(staleness_reasons=list)
    monkeypatch.setattr(ArtifactStore, "load", classmethod(lambda cls, declaration_cls: build_details))

    # --- act / assert -----------------
    release.step_9_check_artifacts_staleness()


def test_the_release_stops_on_detailed_results_of_another_run(release, monkeypatch, capsys):
    """Detailed results whose recorded build details hash differs from the content hash of the shipped build details
    stop the release."""
    # --- arrange ----------------------
    build_details = SimpleNamespace(staleness_reasons=list)
    monkeypatch.setattr(ArtifactStore, "load", classmethod(lambda cls, declaration_cls: build_details))

    def raise_for_other_run(series_id: str) -> None:
        raise ArtifactError("but the shipped build details have content hash 0")

    monkeypatch.setattr(release, "load_benchmark_suites_detailed_results", raise_for_other_run)

    # --- act --------------------------
    with pytest.raises(SystemExit):
        release.step_9_check_artifacts_staleness()

    # --- assert -----------------------
    error = capsys.readouterr().err
    assert re.search(r"detailed results of sb-a cannot be used \(but the shipped build details", error)
    assert "make benchmark-suites-build-details" in error
