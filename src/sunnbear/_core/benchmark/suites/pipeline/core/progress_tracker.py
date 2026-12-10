"""`PipelineProgressTracker` follows a run of the benchmark suite pipeline, and has its progress file written."""

import datetime
from collections.abc import Callable, Mapping, Sequence

from .progress import PipelineProgress, PipelineStageProgress, PipelineStageStatus
from .stage_id import PipelineStageId
from .stage_manifest import PipelineStageManifest
from .workspace import PipelineWorkspace

# `MIN_SEC_BETWEEN_PROGRESS_WRITES` is the shortest time between 2 writes of the progress file while a stage runs. The
# limit keeps the writes few, because a stage reports its work after each finished task, and tasks can finish many
# times per second.
MIN_SEC_BETWEEN_PROGRESS_WRITES = 10.0


# ==================================================================================================
#  PipelineProgressTracker
# ==================================================================================================
class PipelineProgressTracker:
    """`PipelineProgressTracker` keeps the progress of each stage of a run, and has the workspace write it.

    While a stage runs, the stage reports its units of work done out of its total, in a unit of its own choice. The
    tracker estimates the running stage's remaining time from its elapsed time per unit done, the same way for every
    stage.

    The tracker has the workspace write the progress file when a stage starts, finishes, or stops the run, and between
    these moments at most once every `min_sec_between_writes`. The tracker prints nothing; a caller that wants a line
    per finished stage passes `on_stage_finished`.
    """

    def __init__(
        self,
        *,
        stage_ids: Sequence[PipelineStageId] = tuple(PipelineStageId),
        workspace: PipelineWorkspace | None = None,
        on_stage_finished: Callable[[PipelineStageManifest], None] | None = None,
        min_sec_between_writes: float = MIN_SEC_BETWEEN_PROGRESS_WRITES,
    ) -> None:
        """Create a tracker for a run of the stages `stage_ids`, all waiting.

        Args:
            stage_ids: The ids of the run's stages, in run order.
            workspace: The workspace whose progress file the tracker has written; ``None`` to write no file, as for a
                stage that a test runs on its own.
            on_stage_finished: Called with each stage's manifest when the stage finishes.
            min_sec_between_writes: The shortest time between 2 writes of the progress file while a stage runs.
        """
        self.workspace = workspace
        self.on_stage_finished = on_stage_finished
        self.min_sec_between_writes = min_sec_between_writes
        self._stage_progresses = {
            stage_id: PipelineStageProgress(stage_id=stage_id, status=PipelineStageStatus.WAITING)
            for stage_id in stage_ids
        }
        self._running_stage_id: PipelineStageId | None = None
        self._last_written_at: datetime.datetime | None = None

    # --------------------------------------------------------------------------
    #  Events of the run
    # --------------------------------------------------------------------------
    def record_stage_start(self, stage_id: PipelineStageId) -> None:
        """Record that the stage `stage_id` has started, and write the progress file."""
        self._running_stage_id = stage_id
        self._update_stage(stage_id, status=PipelineStageStatus.RUNNING, started_at=self._utc_now())
        self._write()

    def record_units_done(self, *, n_done: int, n_total: int, unit: str) -> None:
        """Record that the running stage has done `n_done` of its `n_total` units of work, counted in `unit`.

        The progress file is written only if at least `min_sec_between_writes` seconds have passed since the progress
        file was last written.

        Raises:
            ValueError: If no stage is running.
        """
        if self._running_stage_id is None:
            raise ValueError("No stage is running.")
        else:
            self._update_stage(self._running_stage_id, unit=unit, n_units_done=n_done, n_units_total=n_total)
            now = self._utc_now()
            if (
                self._last_written_at is None
                or (now - self._last_written_at).total_seconds() >= self.min_sec_between_writes
            ):
                self._write()

    def record_log_entry(self, entry: Mapping[str, str | int | float]) -> None:
        """Add `entry` to the running stage's log entries, and write the progress file.

        Raises:
            ValueError: If no stage is running.
        """
        if self._running_stage_id is None:
            raise ValueError("No stage is running.")
        else:
            log_entries = self._stage_progresses[self._running_stage_id].log_entries
            self._update_stage(self._running_stage_id, log_entries=(*log_entries, dict(entry)))
            self._write()

    def record_stage_finish(self, manifest: PipelineStageManifest) -> None:
        """Record that the stage of `manifest` has finished, write the progress file, and call `on_stage_finished`."""
        self._update_stage(
            manifest.stage_id,
            status=PipelineStageStatus.FINISHED,
            ended_at=self._utc_now(),
            n_candidates_in=manifest.n_candidates_in,
            n_candidates_out=manifest.n_candidates_out,
        )
        self._running_stage_id = None
        self._write()
        if self.on_stage_finished is not None:
            self.on_stage_finished(manifest)

    def record_run_stop(self, stage_id: PipelineStageId) -> None:
        """Record that the stage `stage_id` has stopped the run, and write the progress file."""
        self._update_stage(stage_id, status=PipelineStageStatus.STOPPED, ended_at=self._utc_now())
        self._running_stage_id = None
        self._write()

    # --------------------------------------------------------------------------
    #  Progress
    # --------------------------------------------------------------------------
    def progress(self) -> PipelineProgress:
        """Return the progress of every stage now.

        Each stage that started gets its elapsed time, and the running stage its estimated remaining time.
        """
        now = self._utc_now()
        return PipelineProgress(
            recorded_at=now,
            stages=tuple(
                self._with_times(stage_progress, now=now) for stage_progress in self._stage_progresses.values()
            ),
        )

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    def _update_stage(self, stage_id: PipelineStageId, **changes: object) -> None:
        """Replace the progress of the stage `stage_id` with a copy that holds `changes`."""
        self._stage_progresses[stage_id] = self._stage_progresses[stage_id].model_copy(update=changes)

    def _write(self) -> None:
        """Have the workspace write the progress file, if the tracker has a workspace."""
        progress = self.progress()
        if self.workspace is not None:
            self.workspace.write_progress(progress)
        self._last_written_at = progress.recorded_at

    @staticmethod
    def _with_times(stage_progress: PipelineStageProgress, *, now: datetime.datetime) -> PipelineStageProgress:
        """Return `stage_progress` with its elapsed time, and its remaining time and expected end while it runs.

        The remaining time stays ``None`` until the stage has done a unit.
        """
        if stage_progress.started_at is None:
            return stage_progress
        else:
            end = stage_progress.ended_at if stage_progress.ended_at is not None else now
            elapsed_sec = (end - stage_progress.started_at).total_seconds()
            n_done = stage_progress.n_units_done
            n_total = stage_progress.n_units_total
            if stage_progress.status == PipelineStageStatus.RUNNING and n_done and n_total is not None:
                remaining_sec = elapsed_sec / n_done * (n_total - n_done)
                return stage_progress.model_copy(
                    update={
                        "elapsed_sec": elapsed_sec,
                        "remaining_sec": remaining_sec,
                        "expected_end": now + datetime.timedelta(seconds=remaining_sec),
                    }
                )
            else:
                return stage_progress.model_copy(update={"elapsed_sec": elapsed_sec})

    @staticmethod
    def _utc_now() -> datetime.datetime:
        """Return the current time in UTC; tests replace this method to control the clock."""
        return datetime.datetime.now(datetime.UTC)
