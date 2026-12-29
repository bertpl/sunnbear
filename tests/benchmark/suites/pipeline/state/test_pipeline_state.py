"""`PipelineState` creates each stage's accessor in run order, once every earlier stage has finished, runs a stage on
its accessor, and gives each candidate's drop."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.core import PipelineProgressTracker, PipelineStage, PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.state import (
    CandidateDrop,
    CandidateGenerationStateAccessor,
    IntervalBounds,
    PipelineState,
    SuiteSelectionStateAccessor,
)
from sunnbear._core.benchmark.suites.pipeline.state.pipeline_state import _ACCESSOR_CLASSES
from sunnbear._core.utils.worker_pool import WorkerPool
from tests.benchmark.suites.pipeline.example_states import build_state_before, example_problem_ids


def test_the_state_creates_each_stages_accessor_in_run_order():
    """The first accessor is candidate generation's; once every stage before suite selection has finished, the state
    creates suite selection's accessor, and records the stages that finished."""
    # --- arrange ----------------------
    state = build_state_before(PipelineStageId.SUITE_SELECTION, example_problem_ids(4))

    # --- act --------------------------
    first_accessor = PipelineState().create_state_accessor(PipelineStageId.CANDIDATE_GENERATION)
    last_accessor = state.create_state_accessor(PipelineStageId.SUITE_SELECTION)

    # --- assert -----------------------
    assert type(first_accessor) is CandidateGenerationStateAccessor
    assert type(last_accessor) is SuiteSelectionStateAccessor
    assert (
        state.finished_stage_ids
        == tuple(PipelineStageId)[: list(PipelineStageId).index(PipelineStageId.SUITE_SELECTION)]
    )


def test_the_state_has_an_accessor_class_for_each_stage():
    """The state has 1 accessor class per `PipelineStageId`."""
    # --- act / assert -----------------
    assert set(_ACCESSOR_CLASSES) == set(PipelineStageId)


def test_the_state_refuses_an_accessor_out_of_run_order():
    """An accessor for a stage whose earlier stage has not finished, or a second accessor for the same stage, is
    refused."""
    # --- arrange ----------------------
    state = PipelineState()
    state.create_state_accessor(PipelineStageId.CANDIDATE_GENERATION)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="the next stage to run is s1_candidate_generation"):
        state.create_state_accessor(PipelineStageId.CANDIDATE_VALIDATION)
    with pytest.raises(ValueError, match="the next stage to run is s1_candidate_generation"):
        state.create_state_accessor(PipelineStageId.CANDIDATE_GENERATION)


@pytest.mark.parametrize("is_started", [False, True], ids=["not_started", "finished_before"])
def test_a_stage_finishes_once_after_it_starts(is_started: bool):
    """Finishing a stage without an accessor, or finishing it twice, is refused."""
    # --- arrange ----------------------
    state = PipelineState()
    if is_started:
        state.create_state_accessor(PipelineStageId.CANDIDATE_GENERATION)
        state.finish_stage(PipelineStageId.CANDIDATE_GENERATION)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="has not started, or has finished already"):
        state.finish_stage(PipelineStageId.CANDIDATE_GENERATION)


def test_the_state_gives_each_candidates_drop():
    """A candidate that validation rejects has its drop, and a remaining candidate has none."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids(2)
    state = build_state_before(PipelineStageId.CANDIDATE_VALIDATION, problem_ids)

    # --- act --------------------------
    state.create_state_accessor(PipelineStageId.CANDIDATE_VALIDATION).reject(problem_ids[0], "bound_to_width_ratio")

    # --- assert -----------------------
    assert state.drop_of(problem_ids[0]) == CandidateDrop(
        stage_id=PipelineStageId.CANDIDATE_VALIDATION, reason="bound_to_width_ratio", is_rejection=True
    )
    assert state.drop_of(problem_ids[1]) is None
    assert state.n_remaining_candidates == 1


class _ExampleGenerationStage(PipelineStage[CandidateGenerationStateAccessor]):
    """`_ExampleGenerationStage` adds 2 example candidates."""

    stage_id = PipelineStageId.CANDIDATE_GENERATION
    needs_worker_pool = False

    def run(
        self,
        state_accessor: CandidateGenerationStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Add the candidates, each on ``[-1, 1]``."""
        state_accessor.add_candidates(dict.fromkeys(example_problem_ids(2), IntervalBounds(a=-1.0, b=1.0)))


def test_the_state_runs_a_stage_on_its_accessor_and_finishes_it():
    """`run_stage` runs the stage on the accessor of its `stage_id`, then records that the stage has finished."""
    # --- arrange ----------------------
    state = PipelineState()

    # --- act --------------------------
    state.run_stage(
        _ExampleGenerationStage(), worker_pool=WorkerPool(n_workers=1), progress_tracker=PipelineProgressTracker()
    )

    # --- assert -----------------------
    assert state.n_remaining_candidates == 2
    assert state.finished_stage_ids == (PipelineStageId.CANDIDATE_GENERATION,)
