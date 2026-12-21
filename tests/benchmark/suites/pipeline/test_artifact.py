"""`BenchmarkSuitesBuildDetailsDeclaration` saves the build details as a data artifact,
`load_benchmark_suites_build_details` loads them back, and the declaration refuses an artifact that this sunnbear cannot
read; each built-in series has a detailed results artifact, which must come from the pipeline run behind the build
details."""

import pytest

from sunnbear._core.artifacts import ArtifactError, ArtifactStore
from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES
from sunnbear._core.benchmark.suites.pipeline import (
    DETAILED_RESULTS_DECLARATION_PER_SERIES,
    BenchmarkSuitesBuildDetailsDeclaration,
    DiversityFeatureFactory,
    PipelineStageId,
    load_benchmark_suites_build_details,
    load_benchmark_suites_detailed_results,
)
from tests.benchmark.suites.pipeline.example_states import (
    build_state_before,
    example_problem_ids,
    example_suite_detailed_results,
)


@pytest.fixture(autouse=True)
def _artifact_and_cache_dirs_in_tmp(monkeypatch, tmp_path):
    """Place the artifact's manifest and its download cache in `tmp_path`, so that the tests write no files in the repo
    or the user's cache."""
    monkeypatch.setattr(
        ArtifactStore, "_artifact_dir_of", classmethod(lambda cls, declaration_cls: tmp_path / declaration_cls.name)
    )
    monkeypatch.setenv("SUNNBEAR_CACHE_DIR", str(tmp_path / "cache"))


def test_the_artifact_loads_the_build_details_that_were_saved():
    """The build details that `load_benchmark_suites_build_details` loads give the same files as the saved ones."""
    # --- arrange ----------------------
    build_details = build_state_before(PipelineStageId.SUITE_SELECTION, example_problem_ids(3)).create_build_details()
    ArtifactStore.save(BenchmarkSuitesBuildDetailsDeclaration, build_details)

    # --- act --------------------------
    loaded = load_benchmark_suites_build_details()

    # --- assert -----------------------
    assert loaded.to_files() == build_details.to_files()


def test_the_artifact_refuses_build_details_of_other_core_solver_configs(monkeypatch):
    """Build details saved with the shipped core solver configs cannot be loaded once
    `DiversityFeatureFactory.solver_ids` names other ones."""
    # --- arrange ----------------------
    build_details = build_state_before(PipelineStageId.SUITE_SELECTION, example_problem_ids(3)).create_build_details()
    ArtifactStore.save(BenchmarkSuitesBuildDetailsDeclaration, build_details)
    monkeypatch.setattr(DiversityFeatureFactory, "solver_ids", property(lambda self: ("illinois",)))

    # --- act / assert -----------------
    with pytest.raises(ArtifactError, match=r"cannot read the benchmark suites build details: .* not with"):
        ArtifactStore.load(BenchmarkSuitesBuildDetailsDeclaration)


def test_each_built_in_series_has_a_detailed_results_artifact_named_after_it():
    """The declarations cover exactly the built-in series, each named with its series id, hyphens as underscores."""
    # --- act / assert -----------------
    assert {
        series_id: declaration_cls.name
        for series_id, declaration_cls in DETAILED_RESULTS_DECLARATION_PER_SERIES.items()
    } == {
        series.series_id: f"benchmark_suites_detailed_results_{series.series_id.replace('-', '_')}"
        for series in BUILT_IN_SERIES
    }


@pytest.mark.parametrize("is_of_the_same_run", [True, False], ids=["same run", "other run"])
def test_the_detailed_results_must_come_from_the_run_of_the_build_details(is_of_the_same_run: bool):
    """Detailed results that record the content hash of the saved build details load back; those that record another
    hash are refused."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids(3)
    build_details = build_state_before(PipelineStageId.SUITE_SELECTION, problem_ids).create_build_details()
    build_details_hash = ArtifactStore.save(BenchmarkSuitesBuildDetailsDeclaration, build_details).content_hash
    detailed_results = example_suite_detailed_results(problem_ids)
    recorded_hash = build_details_hash if is_of_the_same_run else "0" * 64
    ArtifactStore.save(
        DETAILED_RESULTS_DECLARATION_PER_SERIES["sb-a"],
        detailed_results,
        input_artifact_hashes={BenchmarkSuitesBuildDetailsDeclaration.name: recorded_hash},
    )

    # --- act / assert -----------------
    if is_of_the_same_run:
        assert load_benchmark_suites_detailed_results("sb-a").solve_results.equals(detailed_results.solve_results)
    else:
        with pytest.raises(ArtifactError, match="but the shipped build details have content hash"):
            load_benchmark_suites_detailed_results("sb-a")


def test_a_series_without_detailed_results_is_refused():
    """A series that is not built in has no detailed results artifact."""
    # --- act / assert -----------------
    with pytest.raises(ArtifactError, match="'other' has no shipped detailed results"):
        load_benchmark_suites_detailed_results("other")


def test_the_detailed_results_artifact_refuses_files_that_this_sunnbear_cannot_read():
    """Files without the table of solves are refused with an `ArtifactError` that names the series."""
    # --- act / assert -----------------
    with pytest.raises(ArtifactError, match="cannot read the detailed results of pub"):
        DETAILED_RESULTS_DECLARATION_PER_SERIES["pub"].from_files({})
