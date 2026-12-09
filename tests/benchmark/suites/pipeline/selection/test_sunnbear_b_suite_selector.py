"""These tests check `SunnbearBSuiteSelector`, which selects the suites of the b-series by a contrastive objective:

- the 2 distances of the objective give the values of the module's table for candidates and stand-ins;
- the diversity score is the geometric mean of the suite's own diversity and its distance to the a-series suite;
- max-div scores a selection with the 2 stand-ins as the 2 terms predict, with the stand-ins' 2 constants;
- the suite lies outside the a-series suite, holds 1 test problem per bin, and records its distance to that suite;
- a selection that leaves a stand-in out stops the pipeline.
"""

from types import SimpleNamespace

import numpy as np
import pytest
from max_div import MaxDivSolverBuilder, Verbosity

from sunnbear._core.benchmark.suites.pipeline.core import PipelineStopError
from sunnbear._core.benchmark.suites.pipeline.diversity_features import FeatureMatrix
from sunnbear._core.benchmark.suites.pipeline.selection import (
    CandidatePool,
    FormulaScaledL1Distance,
    SuiteEdiBinInfo,
    SuiteSeparationInfo,
    SunnbearASuiteSelector,
    SunnbearBSuiteSelector,
)
from sunnbear._core.benchmark.suites.pipeline.selection.sunnbear_b_suite_selector import (
    contrastive_distance_to_a_series_suite,
    contrastive_own_diversity_distance,
)
from tests.benchmark.suites.pipeline.example_states import (
    EXAMPLE_EDI_BIN_MAPPING,
    example_edis_per_bin,
    example_problem_ids,
    example_problem_ids_of_formulas,
)

# Each max-div worker runs this many iterations per candidate of the small pools of these tests; this many iterations
# are enough to meet every constraint that can be met.
_ITERATIONS_PER_CANDIDATE = 20


def _b_series_selector(a_series_suite_test_problems: list[CandidatePool]) -> SunnbearBSuiteSelector:
    """Return a selector of the b-series for the given a-series suites, with the example EDI bin mapping."""
    return SunnbearBSuiteSelector(
        a_series_suite_test_problems=a_series_suite_test_problems,
        edi_bin_mapping=EXAMPLE_EDI_BIN_MAPPING,
        seed=1,
        iterations_per_candidate=_ITERATIONS_PER_CANDIDATE,
    )


def _example_pool(problem_ids: list, features: np.ndarray, edis: list[float] | None = None) -> CandidatePool:
    """Return a pool of the candidates `problem_ids` with `features`, and `edis` or an EDI of 5 each."""
    return CandidatePool(
        feature_matrix=FeatureMatrix(problem_ids=tuple(problem_ids), values=features),
        edis=np.array(edis) if edis is not None else np.full(len(problem_ids), 5.0),
        n_bisection_fevals=40,
    )


def test_the_2_distances_of_the_objective_follow_the_table_of_candidates_and_stand_ins():
    """With 1 feature, a formula number of 2 elements and a weight of 1, a vector holds 6 columns: the feature, the 2
    elements, the number's length, the distance to the a-series suite and the stand-in flag.

    For 2 candidates of formula 99.1 at 0 and 3, the 1st distance is 3/e and the 2nd is the constant 50. For a
    candidate and a stand-in, the 1st is 50 and the 2nd is the candidate's distance to the a-series suite. For the 2
    stand-ins, the 1st is 50 and the 2nd is the constant 0.125."""
    # --- arrange ----------------------
    candidate = np.array([0.0, 99.0, 1.0, 2.0, 0.75, 0.0])
    other_candidate = np.array([3.0, 99.0, 1.0, 2.0, 0.25, 0.0])
    stand_in = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 1.0])
    own_diversity_params = (1, 2, 1.0, 50.0)
    distance_to_a_series_params = (4, 50.0, 0.125)

    # --- act --------------------------
    own_diversity_distances = [
        contrastive_own_diversity_distance(a, b, *own_diversity_params)
        for a, b in ((candidate, other_candidate), (candidate, stand_in), (stand_in, candidate), (stand_in, stand_in))
    ]
    distances_to_a_series_suite = [
        contrastive_distance_to_a_series_suite(a, b, *distance_to_a_series_params)
        for a, b in (
            (candidate, other_candidate),
            (candidate, stand_in),
            (stand_in, other_candidate),
            (stand_in, stand_in),
        )
    ]

    # --- assert -----------------------
    assert own_diversity_distances == pytest.approx([3 / np.e, 50.0, 50.0, 50.0], rel=1e-12)
    assert distances_to_a_series_suite == [50.0, 0.75, 0.25, 0.125]


def test_the_diversity_score_is_the_geomean_of_the_own_diversity_and_the_distance_to_the_a_series_suite():
    """The 3 test problems of a suite lie at 0, 1 and 3 on 1 feature, and the 3 of the a-series suite at 10, 11 and
    13, all of unrelated formulas.

    The suite's separations are 1, 1 and 2, so its own diversity is 2^(1/3). Its test problems lie at 10, 9 and 7 from
    the nearest test problem of the a-series suite, so its distance to that suite is 630^(1/3). The score is the
    geometric mean of the 2."""
    # --- arrange ----------------------
    suite_test_problems = _example_pool(
        example_problem_ids_of_formulas(["f1.1.1", "f2.1.1", "f3.1.1"]), np.array([[0.0], [1.0], [3.0]])
    )
    a_series_suite_test_problems = _example_pool(
        example_problem_ids_of_formulas(["f4.1.1", "f5.1.1", "f6.1.1"]), np.array([[10.0], [11.0], [13.0]])
    )
    selector = _b_series_selector([a_series_suite_test_problems])

    # --- act --------------------------
    distance_to_a_series_suite = selector.compute_distance_to_a_series_suite(suite_test_problems)
    diversity = selector.compute_diversity_score(suite_test_problems)

    # --- assert -----------------------
    assert distance_to_a_series_suite == pytest.approx(630 ** (1 / 3), rel=1e-12)
    assert diversity == pytest.approx(np.sqrt(2 ** (1 / 3) * 630 ** (1 / 3)), rel=1e-12)


@pytest.mark.only_with_numba_jit
def test_max_div_scores_a_selection_with_the_stand_ins_as_the_2_terms_predict():
    """Of 40 candidates with random features, of 3 formulas, max-div scores the selection of the first 8 and the 2
    stand-ins, for an a-series suite of 8 other test problems.

    Each term of the score is a geometric mean over the 10 selected items: the 8 separations of the candidates, and
    the stand-ins' constant twice. The candidates' separations give the suite's own diversity and its distance to the
    a-series suite, which the selector computes outside max-div. The 2 constants are 10 times the sum of the features'
    ranges, and half the smallest distance of a candidate to the a-series suite."""
    # --- arrange ----------------------
    rng = np.random.default_rng(seed=12)
    formula_ids = [("f99.1", "f99.2", "f1.2.3")[idx % 3] for idx in range(48)]
    problem_ids = example_problem_ids_of_formulas(formula_ids)
    pool = _example_pool(problem_ids, rng.random((48, 4)))
    a_series_suite_test_problems = pool.subset(problem_ids[40:])
    candidate_pool = pool.subset(problem_ids[:40])
    selector = _b_series_selector([a_series_suite_test_problems])
    suite_test_problems = candidate_pool.subset(problem_ids[:8])

    # --- act --------------------------
    max_div_problem = selector._build_max_div_problem(candidate_pool, k=8, constraints=())
    solution = (
        MaxDivSolverBuilder(max_div_problem)
        .with_initial_selection(np.array([*range(8), 40, 41]))
        .build()
        .solve(verbosity=Verbosity.SILENT)
    )

    # --- assert -----------------------
    features = candidate_pool.feature_matrix.values
    never_nearest_distance = 10.0 * (features.max(axis=0) - features.min(axis=0)).sum()
    stand_in_pair_distance = 0.5 * (
        FormulaScaledL1Distance.compute_formula_scaled_l1_distances(candidate_pool, a_series_suite_test_problems).min()
    )
    own_diversity = SuiteSeparationInfo.from_candidate_pool(suite_test_problems).formula_scaled_l1_diversity
    distance_to_a_series_suite = selector.compute_distance_to_a_series_suite(suite_test_problems)
    term_1 = (own_diversity**8 * never_nearest_distance**2) ** (1 / 10)
    term_2 = (distance_to_a_series_suite**8 * stand_in_pair_distance**2) ** (1 / 10)
    assert max_div_problem.k == 10
    assert float(solution.score.diversity) == pytest.approx(np.sqrt(term_1 * term_2), rel=1e-5)


@pytest.mark.only_with_numba_jit
def test_the_b_series_suite_lies_outside_the_a_series_suite_and_records_its_distance_to_it():
    """The pool holds 3 candidates per bin of a suite of 64. The a-series suite takes 1 per bin, so the b-series suite
    is selected among the other 2 candidates per bin, and holds 1 of them per bin.

    Its details record its distance to the a-series suite, and its diversity score is the geometric mean of that
    distance and its own formula-scaled L1 diversity."""
    # --- arrange ----------------------
    rng = np.random.default_rng(seed=11)
    pool = _example_pool(
        example_problem_ids(192), rng.random((192, 4)), example_edis_per_bin([3] * 64, suite_size=64).tolist()
    )
    a_series_selector = SunnbearASuiteSelector(
        edi_bin_mapping=EXAMPLE_EDI_BIN_MAPPING, seed=1, iterations_per_candidate=_ITERATIONS_PER_CANDIDATE
    )
    [a_series_details] = a_series_selector.select_suite_details(pool, largest_suite_size=64)
    selector = _b_series_selector([pool.subset(a_series_details.benchmark_suite.problem_ids)])

    # --- act --------------------------
    [b_series_details] = selector.select_suite_details(pool, largest_suite_size=64)

    # --- assert -----------------------
    suite_test_problems = pool.subset(b_series_details.benchmark_suite.problem_ids)
    assert not set(a_series_details.benchmark_suite.problem_ids) & set(b_series_details.benchmark_suite.problem_ids)
    assert b_series_details.edi_bin_info == SuiteEdiBinInfo(
        suite_size=64, merged_bin_ranges=(), n_candidates_per_bin=(2,) * 64, n_test_problems_per_bin=(1,) * 64
    )
    assert b_series_details.distance_to_a_series_suite == selector.compute_distance_to_a_series_suite(
        suite_test_problems
    )
    assert b_series_details.diversity == selector.compute_diversity_score(suite_test_problems) > 0.0


def test_a_selection_that_leaves_a_stand_in_out_stops_the_pipeline(monkeypatch):
    """A stand-in for max-div's solver selects the first 66 items of a search for a suite of 64, which are all
    candidates, so the selection holds no stand-in, and the check after the search stops the pipeline."""

    # --- arrange ----------------------
    class _FirstItemsSolverBuilder:
        """`_FirstItemsSolverBuilder` stands in for max-div's solver builder, and selects the first k items."""

        def __init__(self, max_div_problem: object) -> None:
            """Keep the problem, whose `k` sets the number of items to select."""
            self.max_div_problem = max_div_problem

        def with_seed(self, seed: int) -> "_FirstItemsSolverBuilder":
            """Return the builder, which ignores the seed."""
            return self

        def with_workers(self, target_duration: object, n_workers: int) -> "_FirstItemsSolverBuilder":
            """Return the builder, which ignores the iterations and the workers."""
            return self

        def build(self) -> "_FirstItemsSolverBuilder":
            """Return the builder, which also acts as its solver."""
            return self

        def solve(self, verbosity: object) -> SimpleNamespace:
            """Return a solution that selects the first k items."""
            return SimpleNamespace(i_selected=list(range(self.max_div_problem.k)))

    monkeypatch.setattr(
        "sunnbear._core.benchmark.suites.pipeline.selection.suite_selector.ParallelMaxDivSolverBuilder",
        _FirstItemsSolverBuilder,
    )
    rng = np.random.default_rng(seed=13)
    pool = _example_pool(
        example_problem_ids(192), rng.random((192, 4)), example_edis_per_bin([3] * 64, suite_size=64).tolist()
    )
    selector = _b_series_selector([pool.subset(pool.feature_matrix.problem_ids[:64])])

    # --- act / assert -----------------
    with pytest.raises(
        PipelineStopError, match=r"^The selection holds 66 candidates, where the search asked for 64\.$"
    ):
        selector.select_suite_details(pool, largest_suite_size=64)
