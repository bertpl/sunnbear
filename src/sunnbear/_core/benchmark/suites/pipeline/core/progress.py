"""`PipelineProgress` holds how far a run of the benchmark suite pipeline has come, as its progress file records it."""

import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from .stage_id import PipelineStageId


# ==================================================================================================
#  PipelineProgress
# ==================================================================================================
class PipelineProgress(BaseModel):
    """A `PipelineProgress` records how far each stage of a run has come, at 1 moment of the run.

    Pydantic's validation of the fields is strict: a value of the wrong type is refused, not converted, and unknown
    fields are refused.

    Attributes:
        recorded_at: When the progress was recorded, in UTC.
        stages: The progress of each stage of the run, in run order.
    """

    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")

    recorded_at: datetime.datetime
    stages: tuple["PipelineStageProgress", ...]


# ==================================================================================================
#  PipelineStageProgress
# ==================================================================================================
class PipelineStageProgress(BaseModel):
    """A `PipelineStageProgress` records how far 1 stage of a run has come.

    A stage counts its work in units of its own choice, such as candidates. `PipelineProgressTracker` estimates the
    remaining time from the elapsed time per unit done.

    Pydantic's validation of the fields is strict: a value of the wrong type is refused, not converted, and unknown
    fields are refused.

    Attributes:
        stage_id: The stage's `PipelineStageId`.
        status: Whether the stage waits, runs, finished, or stopped the run.
        started_at: When the stage started, in UTC; ``None`` while it waits.
        ended_at: When the stage finished or stopped the run, in UTC; ``None`` before that.
        n_candidates_in: The number of candidates that the stage received; ``None`` until the stage finishes.
        n_candidates_out: The number of candidates that the stage kept; ``None`` until the stage finishes.
        unit: The stage's unit of work; ``None`` until the stage reports its work.
        n_units_done: The number of units of work that the stage has done; ``None`` until the stage reports its work.
        n_units_total: The number of units of work of the whole stage; ``None`` until the stage reports its work.
        elapsed_sec: The time since the stage started, or the stage's duration once it ended; ``None`` while it waits.
        remaining_sec: The estimated time until the running stage ends; ``None`` while no unit is done, and once the
            stage has ended.
        expected_end: The estimated time at which the running stage ends, in UTC: the time at which the progress was
            recorded, plus `remaining_sec`; ``None`` whenever `remaining_sec` is.
        log_entries: The stage's records of its work, in the order logged, such as the timing of each of its searches.
            The log entries describe how the run went, so they belong in the progress file and never in the build
            details, which stay the same for every run of 1 commit.
    """

    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")

    stage_id: PipelineStageId
    status: "PipelineStageStatus"
    started_at: datetime.datetime | None = None
    ended_at: datetime.datetime | None = None
    n_candidates_in: int | None = None
    n_candidates_out: int | None = None
    unit: str | None = None
    n_units_done: int | None = None
    n_units_total: int | None = None
    elapsed_sec: float | None = None
    remaining_sec: float | None = None
    expected_end: datetime.datetime | None = None
    log_entries: tuple[dict[str, str | int | float], ...] = ()


# ==================================================================================================
#  PipelineStageStatus
# ==================================================================================================
class PipelineStageStatus(StrEnum):
    """`PipelineStageStatus` says whether a stage of a run waits, runs, finished, or stopped the run."""

    WAITING = "waiting"
    RUNNING = "running"
    FINISHED = "finished"
    STOPPED = "stopped"
