"""`PipelineStage` is the base class of a stage of the benchmark suite pipeline."""

from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, ClassVar

from sunnbear._core.problems.core import ProblemId
from sunnbear._core.utils.worker_pool import WorkerPool, WorkerTask

from .stage_id import PipelineStageId

if TYPE_CHECKING:
    # A runtime import would be circular: `progress_tracker` imports this module through `workspace` and
    # `stage_manifest`.
    from .progress_tracker import PipelineProgressTracker

# A stage's parameter value is a JSON scalar, so that its manifest can record it.
type PipelineStageParameterValue = bool | int | float | str

# `MAX_CANDIDATES_PER_TASK` is the largest number of candidates in 1 task of `PipelineStage._run_in_formula_batches`.
# Splitting a large formula over several tasks shortens a stage, because:
# - a stage cannot end before its longest task does;
# - the time per candidate differs widely between candidates, and the candidates next to a slow candidate in a
#   formula's list are usually slow too, so a task of consecutive candidates can hold many slow ones;
# - compiling a formula takes far less time than running 1 slow candidate, so splitting a formula over several workers
#   costs little.
MAX_CANDIDATES_PER_TASK = 50

# `CANDIDATES_UNIT` is the unit in which a stage reports its progress when it runs its candidates in batches with
# `_run_in_formula_batches`.
CANDIDATES_UNIT = "candidates"


# ==================================================================================================
#  PipelineStage
# ==================================================================================================
class PipelineStage[StateAccessorT](ABC):
    """A `PipelineStage` reads what earlier stages found about the candidates, and adds its own information.

    The run passes each stage the state accessor of the stage's `stage_id`, which is all that the stage sees of the
    run's `PipelineState`:

    - the candidates that no stage has dropped;
    - the information of earlier stages that the stage needs;
    - the methods that write the stage's own information and record its drops.

    `StateAccessorT` is the class of that accessor.

    Class attributes:
        stage_id: The stage's `PipelineStageId`, which sets its place in the run order and its state accessor.
        needs_worker_pool: Whether the stage runs tasks in the run's worker pool. `run_stages` stops the pool's workers
            before a stage that runs no tasks in the pool, so that idle workers hold no memory while that stage runs.
    """

    stage_id: ClassVar[PipelineStageId]
    needs_worker_pool: ClassVar[bool]

    @property
    def parameters(self) -> Mapping[str, PipelineStageParameterValue]:
        """Return the values of the stage's parameters, keyed by name, for its `PipelineStageManifest` to record.

        A stage whose results depend on a value given to its constructor, such as a threshold, returns it here; the
        base implementation returns no parameter.
        """
        return {}

    @abstractmethod
    def run(
        self, state_accessor: StateAccessorT, *, worker_pool: WorkerPool, progress_tracker: "PipelineProgressTracker"
    ) -> None:
        """Run the stage on `state_accessor`: read its candidates, and record the stage's information and its drops.

        Args:
            state_accessor: The stage's state accessor.
            worker_pool: The worker pool of the run, whose workers are started only for a stage whose
                `needs_worker_pool` is true. For such a stage:

                - the stage's results must not depend on the pool's number of workers;
                - the stage's tasks must be picklable `WorkerTask`s;
                - a worker has imported the modules that define the run's formulas, and otherwise only what unpickling
                  a task needs.
            progress_tracker: The run's `PipelineProgressTracker`, to which the stage may report its units of work
                done out of its total with `record_units_done`; without a report, the run's progress file holds no
                estimate of the stage's remaining time.
        """

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _run_in_formula_batches[C, R](
        candidates: Sequence[C],
        *,
        problem_id_key: Callable[[C], ProblemId],
        build_task: Callable[[tuple[C, ...]], WorkerTask[list[R]]],
        worker_pool: WorkerPool,
        progress_tracker: "PipelineProgressTracker",
    ) -> dict[ProblemId, R]:
        """Return each candidate's result from `build_task`, keyed by problem id, from batches grouped by formula.

        Each batch becomes 1 task. A batch holds at most `MAX_CANDIDATES_PER_TASK` candidates, or fewer when
        `WorkerPool.split_into_batches` sets a lower maximum. The candidates of a formula that fit in 1 batch go to 1
        task, so most formulas are compiled in only 1 worker. A larger formula is split over several tasks, so that its
        candidates run in several workers.

        Args:
            candidates: The candidates to run, each with a distinct problem id.
            problem_id_key: Returns a candidate's problem id.
            build_task: Builds the task of 1 batch, whose `run` returns 1 result per candidate of the batch, in the
                batch's order.
            worker_pool: The worker pool of the run, which splits the candidates into batches and runs their tasks.
            progress_tracker: The run's `PipelineProgressTracker`, to which the candidates done are reported as each
                batch finishes.
        """
        batches = worker_pool.split_into_batches(
            candidates,
            group_key=lambda candidate: problem_id_key(candidate).formula_id,
            max_batch_size=MAX_CANDIDATES_PER_TASK,
        )
        tasks = {batch_idx: build_task(tuple(batch)) for batch_idx, batch in enumerate(batches)}
        results_by_problem_id: dict[ProblemId, R] = {}
        progress_tracker.record_units_done(n_done=0, n_total=len(candidates), unit=CANDIDATES_UNIT)
        for batch_idx, results in worker_pool.run(tasks):
            results_by_problem_id.update(zip(map(problem_id_key, batches[batch_idx]), results, strict=True))
            progress_tracker.record_units_done(
                n_done=len(results_by_problem_id), n_total=len(candidates), unit=CANDIDATES_UNIT
            )
        return results_by_problem_id
