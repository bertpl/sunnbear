"""This module builds pipeline states on synthetic information, so that a test of 1 stage needs no earlier stage's work.

`build_state_before` runs the state accessors of every stage before a given stage, writes example information through
them, and returns the state, which then creates the given stage's accessor; `build_finished_state` does the same for
every stage. `ExampleStage` writes the example information of `build_state_before` as a stage, so that a run of stages
can write it. `record_calls` records the information that a stage writes through 1 method of its accessor.
"""

from collections.abc import Mapping, Sequence

import numpy as np
import polars as pl
import pytest
from counted_float import FlopType

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS, max_fevals_for
from sunnbear._core.benchmark.runner import solver_flop_count_column_name
from sunnbear._core.benchmark.suites.benchmark_suite import (
    PUB_SERIES,
    SB_A_SERIES,
    SB_B_SERIES,
    SOLVE_RESULTS_SCHEMA,
    BenchmarkSuite,
    BenchmarkSuiteDetailedResults,
)
from sunnbear._core.benchmark.suites.pipeline.core import PipelineProgressTracker, PipelineStage, PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.diversity_features import (
    SNUFFLED_PROPERTIES,
    DiversityFeatureFactory,
    FeatureMatrix,
)
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity
from sunnbear._core.benchmark.suites.pipeline.selection import (
    CandidatePool,
    DifficultyTier,
    EdiBinMapping,
    SuiteSelectionDetails,
)
from sunnbear._core.benchmark.suites.pipeline.state import (
    CharacterizationResults,
    IntervalBounds,
    PipelineState,
    PipelineStateAccessor,
)
from sunnbear._core.problems.core import CRange, ProblemId
from sunnbear._core.utils.worker_pool import WorkerPool

_MAX_FEVALS = max_fevals_for(n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)
_DEFAULT_C_RANGE = CRange(c_min=-1.0, c_max=1.0)


def example_problem_ids(n_candidates: int, *, category_number: int = 99, formula_index: int = 1) -> list[ProblemId]:
    """Return the ids of `n_candidates` candidates of the formula numbered ``(category_number, formula_index)``.

    The number need not belong to a registered formula, because a state of `build_state_before` reads no formula.
    """
    return [ProblemId.from_string(f"f{category_number}.{formula_index}[p={idx + 1}]") for idx in range(n_candidates)]


def example_problem_ids_of_formulas(formula_ids: Sequence[str]) -> tuple[ProblemId, ...]:
    """Return 1 problem id per formula id of `formula_ids`, such as ``f1.2.3``, numbered from ``p=1``."""
    return tuple(ProblemId.from_string(f"{formula_id}[p={idx + 1}]") for idx, formula_id in enumerate(formula_ids))


def example_raw_feature_matrix(problem_ids: Sequence[ProblemId], *, seed: int = 3) -> FeatureMatrix:
    """Return random raw features of `problem_ids`, with evaluation counts in [2, max_fevals] in the solvers block."""
    rng = np.random.default_rng(seed=seed)
    n_solvers_features = len(DiversityFeatureFactory().feature_names) - len(SNUFFLED_PROPERTIES)
    values = np.hstack(
        [
            rng.uniform(2, _MAX_FEVALS, size=(len(problem_ids), n_solvers_features)),
            rng.random((len(problem_ids), len(SNUFFLED_PROPERTIES))),
        ]
    )
    return FeatureMatrix(problem_ids=tuple(problem_ids), values=values)


def example_characterization_results(
    raw_feature_matrix: FeatureMatrix, edis: Mapping[ProblemId, float] | None = None
) -> CharacterizationResults:
    """Return the results of a characterization that keeps every candidate of the matrix, at LOW fidelity.

    The candidates have the EDIs `edis`, by default 10 each; every config has no incorrect solve on them, and
    `DEFAULT_N_BISECTION_FEVALS` as its largest ``n_fevals_eff``.
    """
    if edis is None:
        edis = dict.fromkeys(raw_feature_matrix.problem_ids, 10.0)
    return CharacterizationResults(
        settings=PipelineFidelity.LOW.characterization_settings,
        raw_feature_matrix=raw_feature_matrix,
        edis=edis,
        n_incorrect_solves_per_config=dict.fromkeys(
            raw_feature_matrix.problem_ids, (0,) * len(DiversityFeatureFactory().solver_ids)
        ),
        max_resulting_n_fevals_eff_per_config=dict.fromkeys(
            raw_feature_matrix.problem_ids, (DEFAULT_N_BISECTION_FEVALS,) * len(DiversityFeatureFactory().solver_ids)
        ),
    )


def example_suite_detailed_results(problem_ids: Sequence[ProblemId]) -> BenchmarkSuiteDetailedResults:
    """Return detailed results with 1 correct solve of bisection per test problem of `problem_ids`, at
    `DEFAULT_N_BISECTION_FEVALS` evaluations and all flop counts 0."""
    rows = [
        {
            "problem_id": str(problem_id),
            "solver_id": "bisection",
            "mc_sample_idx": 0,
            "n_fevals": DEFAULT_N_BISECTION_FEVALS,
            "is_correct": True,
            **{solver_flop_count_column_name(flop_type): 0 for flop_type in FlopType},
            "solver_flop_cost": 0.0,
        }
        for problem_id in problem_ids
    ]
    return BenchmarkSuiteDetailedResults(pl.DataFrame(rows, schema=SOLVE_RESULTS_SCHEMA))


def build_state_before(
    stage_id: PipelineStageId,
    problem_ids: Sequence[ProblemId],
    *,
    raw_feature_matrix: FeatureMatrix | None = None,
    edis: Mapping[ProblemId, float] | None = None,
    c_range: CRange = _DEFAULT_C_RANGE,
) -> PipelineState:
    """Return a state in which every stage before `stage_id` has run on `problem_ids` and kept them all.

    The stages write this example information:

    - generation and validation: the interval ``[-1, 1]`` and the c-range `c_range` of each candidate;
    - characterization: the raw features `raw_feature_matrix` (by default those of `example_raw_feature_matrix`) with
      their sub-block scales, the EDIs `edis` (by default 10 for each candidate), and no incorrect solve;
    - suite selection: each candidate's tier from its EDI, the `EdiBinMapping` that `EdiBinMapping.from_edis` builds
      from the EDIs, and 2 suites that no max-div run selected, without bins and a diversity score of 1:
      `sb-<size>a` holds the first half of the candidates, rounded down, and `sb-<size>b` the others;
    - suite detailed results: the `example_suite_detailed_results` of each of those 2 suites.
    """
    state = PipelineState()
    for earlier_stage_id in list(PipelineStageId)[: list(PipelineStageId).index(stage_id)]:
        accessor = state.create_state_accessor(earlier_stage_id)
        _write_example_stage_information(
            accessor, problem_ids, raw_feature_matrix=raw_feature_matrix, edis=edis, c_range=c_range
        )
        state.finish_stage(earlier_stage_id)
    return state


def build_finished_state(
    problem_ids: Sequence[ProblemId], *, edis: Mapping[ProblemId, float] | None = None
) -> PipelineState:
    """Return a state in which every stage has run on `problem_ids` and kept them all.

    The stages write the example information that `build_state_before` describes, with the EDIs `edis`.
    """
    last_stage_id = list(PipelineStageId)[-1]
    state = build_state_before(last_stage_id, problem_ids, edis=edis)
    _write_example_stage_information(
        state.create_state_accessor(last_stage_id),
        problem_ids,
        raw_feature_matrix=None,
        edis=edis,
        c_range=_DEFAULT_C_RANGE,
    )
    state.finish_stage(last_stage_id)
    return state


class ExampleStage(PipelineStage[PipelineStateAccessor]):
    """An `ExampleStage` writes, for its `stage_id`, the example information of `build_state_before`.

    It writes the information on the candidates `problem_ids`, with the defaults of `build_state_before`.
    """

    needs_worker_pool = False

    def __init__(self, stage_id: PipelineStageId, problem_ids: Sequence[ProblemId]) -> None:
        """Create the example stage of the stage `stage_id`, for the candidates `problem_ids`."""
        self.stage_id = stage_id
        self.problem_ids = problem_ids

    def run(
        self,
        state_accessor: PipelineStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Write the stage's example information through `state_accessor`."""
        _write_example_stage_information(
            state_accessor, self.problem_ids, raw_feature_matrix=None, edis=None, c_range=_DEFAULT_C_RANGE
        )


def record_calls(monkeypatch: pytest.MonkeyPatch, accessor_cls: type, method_name: str) -> list[tuple]:
    """Return a list that collects the arguments of each call to the method `method_name` of `accessor_cls`.

    The method still runs, so the state receives the information as it does without the recording.
    """
    calls: list[tuple] = []
    method = getattr(accessor_cls, method_name)

    def recording_method(self: object, *args: object) -> None:
        """Record the arguments of the call, then make the call."""
        calls.append(args)
        method(self, *args)

    monkeypatch.setattr(accessor_cls, method_name, recording_method)
    return calls


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _write_example_stage_information(
    accessor: PipelineStateAccessor,
    problem_ids: Sequence[ProblemId],
    *,
    raw_feature_matrix: FeatureMatrix | None,
    edis: Mapping[ProblemId, float] | None,
    c_range: CRange,
) -> None:
    """Write the example information of the accessor's stage through `accessor`.

    `raw_feature_matrix` and `edis` default as `build_state_before` describes.
    """
    if raw_feature_matrix is None:
        raw_feature_matrix = example_raw_feature_matrix(problem_ids)
    edis = edis if edis is not None else dict.fromkeys(problem_ids, 10.0)
    match accessor.stage_id:
        case PipelineStageId.CANDIDATE_GENERATION:
            accessor.add_candidates(dict.fromkeys(problem_ids, IntervalBounds(a=-1.0, b=1.0)))
        case PipelineStageId.CANDIDATE_VALIDATION:
            accessor.set_c_ranges(dict.fromkeys(problem_ids, c_range))
        case PipelineStageId.CHARACTERIZATION:
            accessor.set_characterization_results(example_characterization_results(raw_feature_matrix, edis))
        case PipelineStageId.SUITE_SELECTION:
            accessor.set_difficulty_tiers(
                {
                    problem_id: DifficultyTier.from_edi(edi, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)
                    for problem_id, edi in edis.items()
                }
            )
            accessor.set_edi_bin_mapping(
                EdiBinMapping.from_edis(np.array(list(edis.values())), n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)
            )
            a_suite_size = len(problem_ids) // 2
            accessor.set_suite_selection_details(
                [
                    SuiteSelectionDetails(benchmark_suite=suite, diversity=1.0)
                    for suite in (
                        BenchmarkSuite(
                            series_id="sb-a",
                            name=f"sb-{a_suite_size}a",
                            aliases=(),
                            problem_ids=tuple(problem_ids[:a_suite_size]),
                        ),
                        BenchmarkSuite(
                            series_id="sb-b",
                            name=f"sb-{len(problem_ids) - a_suite_size}b",
                            aliases=(),
                            problem_ids=tuple(problem_ids[a_suite_size:]),
                        ),
                    )
                ]
            )
        case PipelineStageId.SUITE_DETAILED_RESULTS:
            accessor.set_suite_detailed_results(
                {
                    series_id: example_suite_detailed_results(suite.problem_ids)
                    for series_id, suite in accessor.largest_suite_per_series().items()
                }
            )


# The mapping's ends, 4.3 and 83.0, lie beyond the EDIs of 5 and 80 that the line of tiers B and C reaches at x = 0
# and x = 1.
EXAMPLE_EDI_BIN_MAPPING = EdiBinMapping(edi_lower_end=4.3, edi_upper_end=83.0, n_bisection_fevals=40)


def example_edis_per_bin(n_candidates_per_bin: Sequence[int], *, suite_size: int) -> np.ndarray:
    """Return EDIs that put `n_candidates_per_bin` candidates at the geometric center of each bin of a suite of
    `suite_size`, under `EXAMPLE_EDI_BIN_MAPPING`."""
    edges = EXAMPLE_EDI_BIN_MAPPING.compute_bin_edges(suite_size)
    return np.repeat(np.sqrt(edges[:-1] * edges[1:]), n_candidates_per_bin)


# Each max-div worker runs this many iterations in the search of each suite size in the tests of suite selection: at
# least 20 iterations per candidate on the tests' pools of up to 3 times the suite size, which is enough to meet every
# constraint that can be met.
EXAMPLE_SELECTION_ITERATIONS_PER_WORKER_BY_SUITE_SIZE = {size: 60 * size for size in (16, 32, 64, 128, 256)}

# The hours of each series, keyed by its `series_id`, in the tests of the suite selection stage.
#
# With the constants of each selector class's `SearchTimeEstimator`, these hours cover the setup time of each search
# and give each series about 20 iterations per worker per candidate, or more, on the stage tests' pools of up to 256
# candidates.
EXAMPLE_SELECTION_HOURS_PER_SERIES_ID = {
    SB_A_SERIES.series_id: 6e-3,
    SB_B_SERIES.series_id: 6e-3,
    PUB_SERIES.series_id: 6e-3,
}


def example_candidate_pool(
    problem_ids: Sequence[ProblemId], features: np.ndarray, edis: Sequence[float] | None = None
) -> CandidatePool:
    """Return a pool of the candidates `problem_ids` with the feature rows `features`, and `edis` or EDIs of 5."""
    if edis is None:
        edis = [5.0] * len(problem_ids)
    return CandidatePool(
        feature_matrix=FeatureMatrix(problem_ids=tuple(problem_ids), values=features),
        edis=np.array(edis),
        n_bisection_fevals=40,
    )
