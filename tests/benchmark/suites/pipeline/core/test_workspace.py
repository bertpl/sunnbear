"""`PipelineWorkspace` replaces an earlier run's build details files, suite detailed results files and progress file,
and reads them back."""

import datetime

from sunnbear._core.benchmark.suites.pipeline.core import (
    PipelineProgress,
    PipelineStageId,
    PipelineStageProgress,
    PipelineStageStatus,
    PipelineWorkspace,
)


def test_the_build_details_files_replace_those_of_an_earlier_run_and_read_back(tmp_path):
    """After a run with 2 files, a run with 1 of them leaves only that file, with its new content, and the workspace
    reads it back."""
    # --- arrange ----------------------
    workspace = PipelineWorkspace(tmp_path)
    workspace.write_build_details_files({"run.json": b"first\n", "edis.parquet": b"first edis"})

    # --- act --------------------------
    workspace.write_build_details_files({"run.json": b"second\n"})

    # --- assert -----------------------
    assert workspace.read_build_details_files() == {"run.json": b"second\n"}


def test_the_suite_detailed_results_files_replace_those_of_an_earlier_run_and_read_back(tmp_path):
    """After a run with the files of 2 series, a run with 1 series leaves only that series' files, which the workspace
    reads back; a run without series leaves none."""
    # --- arrange ----------------------
    workspace = PipelineWorkspace(tmp_path)
    workspace.write_suite_detailed_results_files(
        {"sb-a": {"solve_results.parquet": b"first a"}, "sb-b": {"solve_results.parquet": b"first b"}}
    )

    # --- act --------------------------
    workspace.write_suite_detailed_results_files({"sb-a": {"solve_results.parquet": b"second a"}})
    files_after_second_run = workspace.read_suite_detailed_results_files()
    workspace.write_suite_detailed_results_files({})

    # --- assert -----------------------
    assert files_after_second_run == {"sb-a": {"solve_results.parquet": b"second a"}}
    assert workspace.read_suite_detailed_results_files() == {}


def test_the_progress_file_holds_the_latest_progress_and_reads_back(tmp_path):
    """A second write of the progress replaces the first, and leaves no temporary file."""
    # --- arrange ----------------------
    workspace = PipelineWorkspace(tmp_path)
    first = PipelineProgress(
        recorded_at=datetime.datetime(2026, 12, 7, 12, 0, tzinfo=datetime.UTC),
        stages=(
            PipelineStageProgress(stage_id=PipelineStageId.CANDIDATE_GENERATION, status=PipelineStageStatus.WAITING),
        ),
    )
    second = first.model_copy(update={"recorded_at": datetime.datetime(2026, 12, 7, 12, 1, tzinfo=datetime.UTC)})
    workspace.write_progress(first)

    # --- act --------------------------
    workspace.write_progress(second)

    # --- assert -----------------------
    assert workspace.read_progress() == second
    assert [file.name for file in tmp_path.iterdir()] == ["progress.json"]
