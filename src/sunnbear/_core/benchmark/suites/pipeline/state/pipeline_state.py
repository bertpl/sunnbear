"""`PipelineState` holds what a run of the benchmark suite pipeline knows about its candidates."""

from typing import Any

from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteDetailedResults
from sunnbear._core.benchmark.suites.pipeline.core import (
    PipelineProgressTracker,
    PipelineStage,
    PipelineStageId,
    PipelineStop,
)
from sunnbear._core.problems.core import ProblemId
from sunnbear._core.utils.worker_pool import WorkerPool

from .accessors import (
    CandidateGenerationStateAccessor,
    CandidateValidationStateAccessor,
    CharacterizationStateAccessor,
    PipelineStateAccessor,
    SuiteDetailedResultsStateAccessor,
    SuiteSelectionStateAccessor,
)
from .build_details import BenchmarkSuitesBuildDetails
from .candidate_registry import CandidateDrop
from .storage import PipelineStateStorage

_ACCESSOR_CLASSES: dict[PipelineStageId, type[PipelineStateAccessor]] = {
    accessor_cls.stage_id: accessor_cls
    for accessor_cls in (
        CandidateGenerationStateAccessor,
        CandidateValidationStateAccessor,
        CharacterizationStateAccessor,
        SuiteSelectionStateAccessor,
        SuiteDetailedResultsStateAccessor,
    )
}


# ==================================================================================================
#  PipelineState
# ==================================================================================================
class PipelineState:
    """A `PipelineState` holds every candidate of a run, and each stage's information on the candidates.

    The state is mutable, and a run keeps 1 for all its stages. Each stage reaches the state only through the state
    accessor that `create_state_accessor` makes for it.

    The stages run in the order of `PipelineStageId`, so the state makes a stage's accessor only once every earlier
    stage has finished, and the stage then finds the information of every earlier stage.

    A candidate that a stage drops keeps its entry in the state, with the stage, the reason, and whether the stage
    rejected it as invalid; the later stages no longer see the candidate.
    """

    def __init__(self) -> None:
        """Create the state of a run that has no candidates yet."""
        self._storage = PipelineStateStorage()
        self._started_stage_ids: list[PipelineStageId] = []
        self._finished_stage_ids: list[PipelineStageId] = []

    @property
    def n_remaining_candidates(self) -> int:
        """Return the number of candidates that no stage has dropped."""
        return len(self._storage.candidate_registry.remaining_problem_ids)

    @property
    def finished_stage_ids(self) -> tuple[PipelineStageId, ...]:
        """Return the stages that have finished, in run order."""
        return tuple(self._finished_stage_ids)

    def drop_of(self, problem_id: ProblemId) -> CandidateDrop | None:
        """Return the drop of the candidate `problem_id`, or ``None`` if no stage has dropped it.

        Raises:
            KeyError: If `problem_id` is not a candidate of the run.
        """
        return self._storage.candidate_registry.drop_of(problem_id)

    def create_state_accessor(self, stage_id: PipelineStageId) -> PipelineStateAccessor:
        """Return the state accessor of the stage `stage_id`, which the stage then runs on.

        Raises:
            ValueError: If `stage_id` is not the next stage in run order: a stage before it has not finished, or the
                stage has an accessor already.
        """
        next_stage_id = list(PipelineStageId)[len(self._finished_stage_ids)]
        if stage_id != next_stage_id or stage_id in self._started_stage_ids:
            raise ValueError(f"The state creates no accessor for {stage_id}: the next stage to run is {next_stage_id}.")
        else:
            self._started_stage_ids.append(stage_id)
            return _ACCESSOR_CLASSES[stage_id](self._storage)

    def finish_stage(self, stage_id: PipelineStageId) -> None:
        """Record that the stage `stage_id` has run to its end, so that the next stage can start.

        Raises:
            ValueError: If the stage has no accessor yet, or has finished already.
        """
        if stage_id not in self._started_stage_ids or stage_id in self._finished_stage_ids:
            raise ValueError(f"{stage_id} has not started, or has finished already.")
        else:
            self._finished_stage_ids.append(stage_id)

    def create_build_details(self, *, stop: PipelineStop | None = None) -> BenchmarkSuitesBuildDetails:
        """Return the build details of the run, with `stop`: the stage that ended the run early and why, or ``None``.

        Raises:
            ValueError: If a stage that finished did not write a piece of its information.
        """
        unwritten_structure_names_per_stage = {
            stage_id: names
            for stage_id in self._finished_stage_ids
            if (names := self._storage.unwritten_structure_names(stage_id))
        }
        if unwritten_structure_names_per_stage:
            raise ValueError(f"Finished stages did not write their information: {unwritten_structure_names_per_stage}.")
        else:
            return BenchmarkSuitesBuildDetails(
                storage=self._storage, finished_stage_ids=self.finished_stage_ids, stop=stop
            )

    def suite_detailed_results_per_series(self) -> dict[str, BenchmarkSuiteDetailedResults] | None:
        """Return the detailed results of the largest suite of each series, keyed by the series' `series_id`.

        The detailed results are not part of the build details, because each series' results have files of their own.
        Return ``None`` when the suite detailed results stage did not finish.
        """
        if PipelineStageId.SUITE_DETAILED_RESULTS in self._finished_stage_ids:
            return dict(self._storage.suite_detailed_results_per_series or {})
        else:
            return None

    def run_stage(
        self, stage: PipelineStage[Any], *, worker_pool: WorkerPool, progress_tracker: PipelineProgressTracker
    ) -> None:
        """Run `stage` on the state accessor that the state creates for it, then record that the stage has finished.

        `run_stage` reports the stage's start to `progress_tracker`, and `stage` reports its work to `progress_tracker`;
        the caller reports the stage's end, because that report carries the stage's manifest, which the caller builds.

        A stage that raises, for example `PipelineStopError`, does not finish, and the error propagates.

        Raises:
            ValueError: If `stage` is not the next stage in run order.
        """
        state_accessor = self.create_state_accessor(stage.stage_id)
        progress_tracker.record_stage_start(stage.stage_id)
        stage.run(state_accessor, worker_pool=worker_pool, progress_tracker=progress_tracker)
        self.finish_stage(stage.stage_id)
