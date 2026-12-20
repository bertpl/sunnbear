"""The state accessors give a stage only the candidates that no stage has dropped, write each piece of a stage's
information once and only when it covers exactly the remaining candidates, and give the candidate pool only once the
pool can be built."""

import dataclasses
from collections.abc import Callable

import numpy as np
import pytest

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS
from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuite
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.selection import DifficultyTier, EdiBinMapping, SuiteSelectionDetails
from sunnbear._core.benchmark.suites.pipeline.state import (
    IntervalBounds,
    PipelineState,
    PipelineStateAccessor,
    PipelineStateStorage,
)
from sunnbear._core.problems.core import CRange
from tests.benchmark.suites.pipeline.example_states import (
    build_state_before,
    example_characterization_results,
    example_problem_ids,
    example_raw_feature_matrix,
    example_suite_detailed_results,
)

_PROBLEM_IDS = example_problem_ids(3)
_C_RANGE = CRange(c_min=-1.0, c_max=1.0)


def _accessor(stage_id: PipelineStageId) -> PipelineStateAccessor:
    """Return the accessor of `stage_id` on a state in which every earlier stage kept the 3 example candidates."""
    return build_state_before(stage_id, _PROBLEM_IDS).create_state_accessor(stage_id)


def _selection_details(series_id: str, name: str, problem_ids: list) -> SuiteSelectionDetails:
    """Return the selection details of a suite of `problem_ids` that no max-div run selected, without bins."""
    return SuiteSelectionDetails(
        benchmark_suite=BenchmarkSuite(series_id=series_id, name=name, aliases=(), problem_ids=tuple(problem_ids)),
        diversity=1.0,
    )


# Each entry is an accessor method that stores information on every remaining candidate, with the stage whose
# accessor has the method.
_WRITES_OF_EACH_CANDIDATE: dict[str, tuple[PipelineStageId, Callable[[PipelineStateAccessor, list], None]]] = {
    "c_ranges": (
        PipelineStageId.CANDIDATE_VALIDATION,
        lambda accessor, problem_ids: accessor.set_c_ranges(dict.fromkeys(problem_ids, _C_RANGE)),
    ),
    "characterization_results": (
        PipelineStageId.CHARACTERIZATION,
        lambda accessor, problem_ids: accessor.set_characterization_results(
            example_characterization_results(example_raw_feature_matrix(problem_ids))
        ),
    ),
    "difficulty_tiers": (
        PipelineStageId.SUITE_SELECTION,
        lambda accessor, problem_ids: accessor.set_difficulty_tiers(dict.fromkeys(problem_ids, DifficultyTier.A)),
    ),
    "suite_selection_details": (
        PipelineStageId.SUITE_SELECTION,
        lambda accessor, problem_ids: accessor.set_suite_selection_details(
            [
                _selection_details("sb-a", "sb-2a", problem_ids[:2]),
                _selection_details("sb-b", "sb-1b", problem_ids[2:]),
            ]
        ),
    ),
}

# Each entry is an accessor method that registers the candidates or stores information that is not kept per
# candidate, with the stage whose accessor has the method.
_OTHER_WRITES: dict[str, tuple[PipelineStageId, Callable[[PipelineStateAccessor, list], None]]] = {
    "edi_bin_mapping": (
        PipelineStageId.SUITE_SELECTION,
        lambda accessor, problem_ids: accessor.set_edi_bin_mapping(
            EdiBinMapping(edi_lower_end=4.0, edi_upper_end=90.0, n_bisection_fevals=40)
        ),
    ),
    "candidates": (
        PipelineStageId.CANDIDATE_GENERATION,
        lambda accessor, problem_ids: accessor.add_candidates(
            dict.fromkeys(problem_ids, IntervalBounds(a=-1.0, b=1.0))
        ),
    ),
    "suite_detailed_results_per_series": (
        PipelineStageId.SUITE_DETAILED_RESULTS,
        lambda accessor, problem_ids: accessor.set_suite_detailed_results(
            {
                series_id: example_suite_detailed_results(suite.problem_ids)
                for series_id, suite in accessor.largest_suite_per_series().items()
            }
        ),
    ),
}


@pytest.mark.parametrize("write_name", list(_WRITES_OF_EACH_CANDIDATE))
def test_a_write_covers_exactly_the_remaining_candidates(write_name: str):
    """Information that misses 1 remaining candidate is refused; information on every remaining candidate is stored."""
    # --- arrange ----------------------
    stage_id, write = _WRITES_OF_EACH_CANDIDATE[write_name]
    accessor = _accessor(stage_id)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="takes information on 3 candidates: 0 other candidates given, 1 missing"):
        write(accessor, _PROBLEM_IDS[:2])
    write(accessor, _PROBLEM_IDS)


@pytest.mark.parametrize("write_name", [*_WRITES_OF_EACH_CANDIDATE, *_OTHER_WRITES])
def test_each_piece_of_information_is_written_once(write_name: str):
    """An accessor method refuses to write the same piece of information a second time."""
    # --- arrange ----------------------
    stage_id, write = {**_WRITES_OF_EACH_CANDIDATE, **_OTHER_WRITES}[write_name]
    accessor = _accessor(stage_id)
    write(accessor, _PROBLEM_IDS)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="writes each piece of its stage's information once"):
        write(accessor, _PROBLEM_IDS)


def test_the_writes_cover_every_structure_of_the_storage():
    """The 2 tables of writes name every structure of `PipelineStateStorage`; `candidates` writes the registry and
    the interval bounds."""
    # --- act / assert -----------------
    assert {*_WRITES_OF_EACH_CANDIDATE, *_OTHER_WRITES} - {"candidates"} == {
        field.name for field in dataclasses.fields(PipelineStateStorage)
    } - {"candidate_registry", "interval_bounds"}


def test_an_accessor_gives_and_takes_only_the_remaining_candidates():
    """After validation rejects 1 candidate, its accessor gives the bounds of the other 2 only, refuses to reject the
    candidate again, and characterization's accessor gives the c-ranges of the other 2 only."""
    # --- arrange ----------------------
    state = build_state_before(PipelineStageId.CANDIDATE_VALIDATION, _PROBLEM_IDS)
    accessor = state.create_state_accessor(PipelineStageId.CANDIDATE_VALIDATION)

    # --- act --------------------------
    accessor.reject(_PROBLEM_IDS[0], "bound_to_width_ratio")
    accessor.set_c_ranges(dict.fromkeys(_PROBLEM_IDS[1:], _C_RANGE))
    state.finish_stage(PipelineStageId.CANDIDATE_VALIDATION)

    # --- assert -----------------------
    assert list(accessor.interval_bounds()) == _PROBLEM_IDS[1:]
    with pytest.raises(ValueError, match="dropped already"):
        accessor.reject(_PROBLEM_IDS[0], "bound_to_width_ratio")
    assert list(state.create_state_accessor(PipelineStageId.CHARACTERIZATION).c_ranges()) == _PROBLEM_IDS[1:]


def test_the_candidate_pool_pairs_each_candidate_with_its_features_edi_and_tier():
    """Suite selection's pool holds each candidate's scaled features and EDI from characterization, and the tier of
    that EDI for `DEFAULT_N_BISECTION_FEVALS`, in the order of candidate generation."""
    # --- arrange ----------------------
    edis = dict(zip(_PROBLEM_IDS, [5.0, 30.0, 15.0], strict=True))
    accessor = build_state_before(PipelineStageId.SUITE_SELECTION, _PROBLEM_IDS, edis=edis).create_state_accessor(
        PipelineStageId.SUITE_SELECTION
    )

    # --- act --------------------------
    candidate_pool = accessor.candidate_pool()

    # --- assert -----------------------
    assert candidate_pool.feature_matrix.problem_ids == tuple(_PROBLEM_IDS)
    np.testing.assert_array_equal(candidate_pool.edis, list(edis.values()))
    assert candidate_pool.n_bisection_fevals == DEFAULT_N_BISECTION_FEVALS
    assert list(candidate_pool.difficulty_tiers.values()) == [DifficultyTier.A, DifficultyTier.C, DifficultyTier.B]


def _state_with_characterization_finished_without_results() -> PipelineState:
    """Return a state in which characterization finished on the 3 example candidates without storing its results."""
    state = build_state_before(PipelineStageId.CHARACTERIZATION, _PROBLEM_IDS)
    state.create_state_accessor(PipelineStageId.CHARACTERIZATION)
    state.finish_stage(PipelineStageId.CHARACTERIZATION)
    return state


@pytest.mark.parametrize(
    "build_state, message",
    [
        (lambda: build_state_before(PipelineStageId.SUITE_SELECTION, _PROBLEM_IDS[:1]), "needs the scales"),
        (_state_with_characterization_finished_without_results, "needs the results"),
    ],
)
def test_the_candidate_pool_needs_the_results_and_scales_of_characterization(build_state, message):
    """Suite selection's accessor gives no pool when characterization stored no results, or kept 1 candidate only and so
    has no scales."""
    # --- arrange ----------------------
    accessor = build_state().create_state_accessor(PipelineStageId.SUITE_SELECTION)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        accessor.candidate_pool()


def test_the_largest_suite_of_each_series_is_given():
    """When suite selection selected 2 nested suites of the a-series and 1 of the b-series, the accessor of the suite
    detailed results gives the larger a-series suite and the b-series suite."""
    # --- arrange ----------------------
    state = build_state_before(PipelineStageId.SUITE_SELECTION, _PROBLEM_IDS)
    accessor = state.create_state_accessor(PipelineStageId.SUITE_SELECTION)
    accessor.set_difficulty_tiers(dict.fromkeys(_PROBLEM_IDS, DifficultyTier.A))
    accessor.set_edi_bin_mapping(EdiBinMapping(edi_lower_end=4.0, edi_upper_end=90.0, n_bisection_fevals=40))
    accessor.set_suite_selection_details(
        [
            _selection_details("sb-a", "sb-2a", _PROBLEM_IDS[:2]),
            _selection_details("sb-a", "sb-1a", _PROBLEM_IDS[:1]),
            _selection_details("sb-b", "sb-1b", _PROBLEM_IDS[2:]),
        ]
    )
    state.finish_stage(PipelineStageId.SUITE_SELECTION)

    # --- act --------------------------
    largest_suite_per_series = state.create_state_accessor(
        PipelineStageId.SUITE_DETAILED_RESULTS
    ).largest_suite_per_series()

    # --- assert -----------------------
    assert {series_id: suite.name for series_id, suite in largest_suite_per_series.items()} == {
        "sb-a": "sb-2a",
        "sb-b": "sb-1b",
    }


@pytest.mark.parametrize(
    "build_problem_ids_per_series, message",
    [
        (lambda suites: {"sb-a": suites["sb-a"].problem_ids}, "takes detailed results of the series"),
        (
            lambda suites: {"sb-a": suites["sb-a"].problem_ids, "sb-b": suites["sb-b"].problem_ids[:1]},
            "0 other candidates given, 1 missing",
        ),
    ],
    ids=["missing_series", "missing_test_problem"],
)
def test_the_suite_detailed_results_cover_exactly_the_largest_suite_of_each_series(
    build_problem_ids_per_series, message
):
    """Detailed results without the b-series, or without 1 test problem of its suite, are refused."""
    # --- arrange ----------------------
    accessor = _accessor(PipelineStageId.SUITE_DETAILED_RESULTS)
    problem_ids_per_series = build_problem_ids_per_series(accessor.largest_suite_per_series())

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message):
        accessor.set_suite_detailed_results(
            {
                series_id: example_suite_detailed_results(problem_ids)
                for series_id, problem_ids in problem_ids_per_series.items()
            }
        )
