"""`PipelineWorkspace` replaces an earlier run's build details files and progress file, and reads both back."""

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
