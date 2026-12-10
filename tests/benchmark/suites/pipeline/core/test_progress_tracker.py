"""`PipelineProgressTracker` keeps each stage's progress and log entries, estimates the running stage's remaining time,
and has the workspace write the progress file at a stage's start and end and at each log entry, and in between at most
once every `min_sec_between_writes`."""

import datetime

import pytest

from sunnbear._core.benchmark.suites.pipeline.core import (
    PipelineProgressTracker,
    PipelineStageId,
    PipelineStageManifest,
    PipelineStageStatus,
    PipelineWorkspace,
)

_T0 = datetime.datetime(2026, 12, 7, 12, 0, tzinfo=datetime.UTC)
_STAGE_IDS = (PipelineStageId.CANDIDATE_GENERATION, PipelineStageId.CANDIDATE_VALIDATION)


class _Clock:
    """`_Clock` is a clock that a test moves forward by hand, in place of the tracker's clock."""

    def __init__(self) -> None:
        """Start the clock at `_T0`."""
        self.now = _T0

    def advance(self, seconds: float) -> None:
        """Move the clock `seconds` forward."""
        self.now += datetime.timedelta(seconds=seconds)


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> _Clock:
    """Return a clock that the tracker reads in place of the current time."""
    clock = _Clock()
    monkeypatch.setattr(PipelineProgressTracker, "_utc_now", staticmethod(lambda: clock.now))
    return clock


def _manifest(stage_id: PipelineStageId) -> PipelineStageManifest:
    """Return a manifest of `stage_id` that received 10 candidates and kept 7."""
    return PipelineStageManifest(
        stage_id=stage_id,
        parameters={},
        sunnbear_version="0.0.0",
        n_candidates_in=10,
        n_candidates_out=7,
        started_at=_T0,
        duration_sec=1.0,
        n_workers=1,
    )


def test_the_running_stage_s_remaining_time_follows_its_time_per_unit_done(clock):
    """A stage that took 30 s for 10 of its 40 units has 90 s left, and is expected to end 90 s after now."""
    # --- arrange ----------------------
    tracker = PipelineProgressTracker(stage_ids=_STAGE_IDS)
    tracker.record_stage_start(PipelineStageId.CANDIDATE_GENERATION)

    # --- act --------------------------
    clock.advance(30.0)
    tracker.record_units_done(n_done=10, n_total=40, unit="candidates")
    progress = tracker.progress()

    # --- assert -----------------------
    running, waiting = progress.stages
    assert running.status == PipelineStageStatus.RUNNING
    assert (running.n_units_done, running.n_units_total, running.unit) == (10, 40, "candidates")
    assert running.elapsed_sec == 30.0
    assert running.remaining_sec == 90.0
    assert running.expected_end == clock.now + datetime.timedelta(seconds=90.0)
    assert waiting.status == PipelineStageStatus.WAITING
    assert waiting.started_at is None


def test_a_stage_with_no_unit_done_has_no_remaining_time(clock):
    """Before its first unit is done, a running stage's remaining time is unknown."""
    # --- arrange ----------------------
    tracker = PipelineProgressTracker(stage_ids=_STAGE_IDS)
    tracker.record_stage_start(PipelineStageId.CANDIDATE_GENERATION)

    # --- act --------------------------
    clock.advance(5.0)
    tracker.record_units_done(n_done=0, n_total=40, unit="candidates")

    # --- assert -----------------------
    running = tracker.progress().stages[0]
    assert running.elapsed_sec == 5.0
    assert running.remaining_sec is None
    assert running.expected_end is None


def test_a_finished_stage_records_its_counts_and_duration_and_calls_back(clock):
    """A finished stage holds its manifest's counts, its duration as its elapsed time, and no remaining time; the
    tracker calls `on_stage_finished` with the manifest."""
    # --- arrange ----------------------
    finished_manifests = []
    tracker = PipelineProgressTracker(stage_ids=_STAGE_IDS, on_stage_finished=finished_manifests.append)
    tracker.record_stage_start(PipelineStageId.CANDIDATE_GENERATION)
    tracker.record_units_done(n_done=1, n_total=4, unit="candidates")
    manifest = _manifest(PipelineStageId.CANDIDATE_GENERATION)

    # --- act --------------------------
    clock.advance(12.0)
    tracker.record_stage_finish(manifest)
    clock.advance(100.0)

    # --- assert -----------------------
    finished = tracker.progress().stages[0]
    assert finished.status == PipelineStageStatus.FINISHED
    assert (finished.n_candidates_in, finished.n_candidates_out) == (10, 7)
    assert finished.elapsed_sec == 12.0
    assert finished.remaining_sec is None
    assert finished_manifests == [manifest]


def test_a_stage_that_stops_the_run_is_recorded_as_stopped(clock):
    """A stage that stops the run gets the status stopped and an end time, and no counts of candidates."""
    # --- arrange ----------------------
    tracker = PipelineProgressTracker(stage_ids=_STAGE_IDS)
    tracker.record_stage_start(PipelineStageId.CANDIDATE_GENERATION)

    # --- act --------------------------
    clock.advance(3.0)
    tracker.record_run_stop(PipelineStageId.CANDIDATE_GENERATION)

    # --- assert -----------------------
    stopped = tracker.progress().stages[0]
    assert stopped.status == PipelineStageStatus.STOPPED
    assert stopped.ended_at == clock.now
    assert stopped.n_candidates_out is None


def test_reports_between_a_stage_s_start_and_end_are_written_at_most_once_per_interval(tmp_path, clock):
    """With `min_sec_between_writes` at 10 s, a report 4 s after the file was last written leaves the file as it was,
    and a report 10 s after the file was last written rewrites the file; the stage's end always rewrites the file."""
    # --- arrange ----------------------
    workspace = PipelineWorkspace(tmp_path)
    tracker = PipelineProgressTracker(stage_ids=_STAGE_IDS, workspace=workspace, min_sec_between_writes=10.0)
    tracker.record_stage_start(PipelineStageId.CANDIDATE_GENERATION)

    # --- act --------------------------
    clock.advance(4.0)
    tracker.record_units_done(n_done=1, n_total=4, unit="candidates")
    units_done_after_4_sec = workspace.read_progress().stages[0].n_units_done
    clock.advance(6.0)
    tracker.record_units_done(n_done=2, n_total=4, unit="candidates")
    units_done_after_10_sec = workspace.read_progress().stages[0].n_units_done
    clock.advance(1.0)
    tracker.record_units_done(n_done=4, n_total=4, unit="candidates")
    tracker.record_stage_finish(_manifest(PipelineStageId.CANDIDATE_GENERATION))

    # --- assert -----------------------
    assert units_done_after_4_sec is None
    assert units_done_after_10_sec == 2
    final = workspace.read_progress().stages[0]
    assert (final.status, final.n_units_done) == (PipelineStageStatus.FINISHED, 4)


@pytest.mark.parametrize(
    "record",
    [
        pytest.param(
            lambda tracker: tracker.record_units_done(n_done=1, n_total=2, unit="candidates"), id="units_done"
        ),
        pytest.param(lambda tracker: tracker.record_log_entry({"suite_name": "sb-64a"}), id="log_entry"),
    ],
)
def test_a_report_with_no_running_stage_is_refused(record):
    """Units of work and log entries can only be reported while a stage runs."""
    # --- arrange ----------------------
    tracker = PipelineProgressTracker(stage_ids=_STAGE_IDS)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="No stage is running"):
        record(tracker)


def test_a_log_entry_joins_the_running_stage_and_is_written_at_once(tmp_path):
    """A log entry is added to the running stage's log entries, in order, and the progress file holds it at once."""
    # --- arrange ----------------------
    workspace = PipelineWorkspace(tmp_path)
    tracker = PipelineProgressTracker(stage_ids=_STAGE_IDS, workspace=workspace)
    tracker.record_stage_start(PipelineStageId.CANDIDATE_GENERATION)

    # --- act --------------------------
    tracker.record_log_entry({"suite_name": "sb-64a", "measured_sec": 1.5})
    tracker.record_log_entry({"measured_to_modeled_time_ratio": 0.9})

    # --- assert -----------------------
    expected_log_entries = ({"suite_name": "sb-64a", "measured_sec": 1.5}, {"measured_to_modeled_time_ratio": 0.9})
    assert tracker.progress().stages[0].log_entries == expected_log_entries
    assert workspace.read_progress().stages[0].log_entries == expected_log_entries
