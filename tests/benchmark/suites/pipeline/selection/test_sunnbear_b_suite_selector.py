"""These tests check `SunnbearBSuiteSelector`, which selects the suites of the b-series by a contrastive objective:

- the 2 distances of the objective give the values of the table in the module docstring of `sunnbear_b_suite_selector`
  for candidates and stand-ins;
- the diversity score is the geometric mean of the suite's own diversity and its distance to the a-series suite;
- max-div scores a selection with the 2 stand-ins as the 2 terms predict, with the stand-ins' 2 constants;
- the search for the suite of 1024 stores the distance between 2 candidates with 16 bits, and computes the distance
  to the a-series suite on demand;
- the suite lies outside the a-series suite, holds 1 test problem per bin, and records its distance to that suite;
- a selection that leaves a stand-in out stops the pipeline.
"""

import numpy as np
import pytest
from max_div import MaxDivSolverBuilder, Verbosity
from max_div.solver import DistanceStorageType

from sunnbear._core.benchmark.suites.pipeline.core import PipelineStopError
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
    contrastive_distance_within_b_series,
)
from tests.benchmark.suites.pipeline.example_states import (
    EXAMPLE_EDI_BIN_MAPPING,
    EXAMPLE_SELECTION_ITERATIONS_PER_WORKER_BY_SUITE_SIZE,
    example_candidate_pool,
    example_edis_per_bin,
    example_problem_ids,
    example_problem_ids_of_formulas,
)
from tests.benchmark.suites.pipeline.selection.first_items_solver_builder import (
    PARALLEL_SOLVER_BUILDER_PATH,
    FirstItemsSolverBuilder,
    record_distance_storage_calls,
)


def _b_series_selector(a_series_test_problems_per_suite: list[CandidatePool]) -> SunnbearBSuiteSelector:
    """Return a selector of the b-series for the given a-series suites, with the example EDI bin mapping."""
    return SunnbearBSuiteSelector(
        a_series_test_problems_per_suite=a_series_test_problems_per_suite,
        edi_bin_mapping=EXAMPLE_EDI_BIN_MAPPING,
        seed=1,
        iterations_per_worker_by_suite_size=EXAMPLE_SELECTION_ITERATIONS_PER_WORKER_BY_SUITE_SIZE,
    )


def test_the_2_distances_of_the_objective_follow_the_table_of_candidates_and_stand_ins():
    """With 1 feature, a formula number of 2 elements and a weight of 1, a vector holds 6 columns: the feature, the 2
    elements, the number's length, the distance to the a-series suite and the stand-in flag.

    The 1st and the 2nd distance are:

    - 3/e and the constant 50, for 2 candidates of formula 99.1 at 0 and 3: their L1 distance of 3 times the formula
      scale factor exp(-1) of 2 equal formulas;
    - 50 and the candidate's distance to the a-series suite, for a candidate and a stand-in;
    - 50 and the constant 0.125, for the 2 stand-ins."""
    # --- arrange ----------------------
    candidate = np.array([0.0, 99.0, 1.0, 2.0, 0.75, 0.0])
    other_candidate = np.array([3.0, 99.0, 1.0, 2.0, 0.25, 0.0])
    stand_in = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 1.0])
    params_of_distance_within_b_series = (1, 2, 1.0, 5, 50.0)
    params_of_distance_to_a_series_suite = (4, 50.0, 0.125)

    # --- act --------------------------
    contrastive_distances_within_b_series = [
        contrastive_distance_within_b_series(a, b, *params_of_distance_within_b_series)
        for a, b in ((candidate, other_candidate), (candidate, stand_in), (stand_in, candidate), (stand_in, stand_in))
    ]
    contrastive_distances_to_a_series_suite = [
        contrastive_distance_to_a_series_suite(a, b, *params_of_distance_to_a_series_suite)
        for a, b in (
            (candidate, other_candidate),
            (candidate, stand_in),
            (stand_in, other_candidate),
            (stand_in, stand_in),
        )
    ]

    # --- assert -----------------------
    assert contrastive_distances_within_b_series == pytest.approx([3 / np.e, 50.0, 50.0, 50.0], rel=1e-12)
    assert contrastive_distances_to_a_series_suite == [50.0, 0.75, 0.25, 0.125]


def test_the_diversity_score_is_the_geomean_of_the_own_diversity_and_the_distance_to_the_a_series_suite():
    """The 3 test problems of a suite lie at 0, 1 and 3 on 1 feature, and the 3 of the a-series suite at 10, 11 and
    13, all of unrelated formulas.

    The suite's separations are 1, 1 and 2, so its own diversity is 2^(1/3). Its test problems lie at 10, 9 and 7 from
    the nearest test problem of the a-series suite, so its distance to that suite is 630^(1/3). The score is the
    geometric mean of the 2."""
    # --- arrange ----------------------
    suite_test_problems = example_candidate_pool(
        example_problem_ids_of_formulas(["f1.1.1", "f2.1.1", "f3.1.1"]), np.array([[0.0], [1.0], [3.0]])
    )
    a_series_suite_test_problems = example_candidate_pool(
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
@pytest.mark.parametrize(
    "a_series_feature_shift", [0.0, 100.0], ids=["a_series_suite_nearby", "a_series_suite_far_away"]
)
def test_max_div_scores_a_selection_with_the_stand_ins_as_the_2_terms_predict(a_series_feature_shift: float):
    """The pool holds 40 candidates of 3 formulas with random features, and the a-series suite holds 8 other test
    problems. max-div scores the selection of the first 8 candidates and the 2 stand-ins.

    Each term of the score is a geometric mean over the 10 selected items: the 8 separations of the candidates, and
    the stand-ins' constant twice.

    The candidates' separations give the suite's own diversity and its distance to the a-series suite, which the
    selector computes outside max-div. The prediction also holds for an a-series suite that lies farther from the
    candidates than the candidates' features range."""
    # --- arrange ----------------------
    rng = np.random.default_rng(seed=12)
    formula_ids = [("f99.1", "f99.2", "f1.2.3")[idx % 3] for idx in range(48)]
    problem_ids = example_problem_ids_of_formulas(formula_ids)
    features = rng.random((48, 4))
    features[40:] += a_series_feature_shift
    pool = example_candidate_pool(problem_ids, features)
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
    distances_to_a_series_suite = FormulaScaledL1Distance.compute_formula_scaled_l1_distances(
        candidate_pool, a_series_suite_test_problems
    ).min(axis=1)
    never_nearest_distance = 10.0 * max(
        FormulaScaledL1Distance.compute_distance_upper_bound(candidate_pool), distances_to_a_series_suite.max()
    )
    stand_in_pair_distance = 0.5 * distances_to_a_series_suite.min()
    own_diversity = SuiteSeparationInfo.from_candidate_pool(suite_test_problems).formula_scaled_l1_diversity
    distance_to_a_series_suite = selector.compute_distance_to_a_series_suite(suite_test_problems)
    term_1 = (own_diversity**8 * never_nearest_distance**2) ** (1 / 10)
    term_2 = (distance_to_a_series_suite**8 * stand_in_pair_distance**2) ** (1 / 10)
    assert max_div_problem.k == 10
    assert float(solution.score.diversity) == pytest.approx(np.sqrt(term_1 * term_2), rel=1e-5)


@pytest.mark.parametrize(
    "suite_size, calls_expected",
    [
        (
            1024,
            [
                (
                    DistanceStorageType.AUTO,
                    {
                        "contrastive_within_b_series": DistanceStorageType.FULL_MATRIX_16BIT,
                        "contrastive_to_a_series_suite": DistanceStorageType.LAZY,
                    },
                )
            ],
        ),
        (512, []),
    ],
)
def test_the_search_for_1024_stores_only_the_distances_between_candidates(monkeypatch, suite_size, calls_expected):
    """The search for 1024 test problems has max-div store the distance between 2 candidates in a 16-bit matrix, and
    compute the distance to the a-series suite on demand; the search for 512 leaves the storage to max-div."""
    # --- arrange ----------------------
    calls = record_distance_storage_calls(monkeypatch)
    rng = np.random.default_rng(seed=14)
    pool = example_candidate_pool(example_problem_ids(2 * suite_size), rng.random((2 * suite_size, 4)))
    problem_ids = pool.feature_matrix.problem_ids
    selector = _b_series_selector([pool.subset(problem_ids[:suite_size])])
    selector.iterations_per_worker_by_suite_size = {suite_size: 1}

    # --- act --------------------------
    selector.select_diverse_problem_ids(pool.subset(problem_ids[suite_size:]), selection_size=suite_size)

    # --- assert -----------------------
    assert calls == calls_expected


@pytest.mark.only_with_numba_jit
def test_max_div_uses_the_storage_types_of_the_search_for_1024():
    """On a small pool, max-div accepts the storage types of the search for 1024 test problems: its solution reports
    that the distance between 2 candidates is stored in a 16-bit matrix, and that the distance to the a-series suite is
    computed on demand."""
    # --- arrange ----------------------
    rng = np.random.default_rng(seed=15)
    pool = example_candidate_pool(example_problem_ids(48), rng.random((48, 4)))
    problem_ids = pool.feature_matrix.problem_ids
    selector = _b_series_selector([pool.subset(problem_ids[40:])])
    max_div_problem = selector._build_max_div_problem(pool.subset(problem_ids[:40]), k=8, constraints=())

    # --- act --------------------------
    solution = (
        selector._set_distance_storage(MaxDivSolverBuilder(max_div_problem), max_div_problem, suite_size=1024)
        .with_initial_selection(np.array([*range(8), 40, 41]))
        .build()
        .solve(verbosity=Verbosity.SILENT)
    )

    # --- assert -----------------------
    assert solution.distance_storage.per_store == (
        ("contrastive_within_b_series", DistanceStorageType.FULL_MATRIX_16BIT),
        ("contrastive_to_a_series_suite", DistanceStorageType.LAZY),
    )


@pytest.mark.only_with_numba_jit
def test_the_b_series_suite_lies_outside_the_a_series_suite_and_records_its_distance_to_it():
    """The pool holds 3 candidates per bin of a suite of 64. The a-series suite takes 1 per bin, so the b-series suite
    is selected among the other 2 candidates per bin, and holds 1 of them per bin.

    Its details record its distance to the a-series suite, and its diversity score is the geometric mean of that
    distance and its own formula-scaled L1 diversity."""
    # --- arrange ----------------------
    rng = np.random.default_rng(seed=11)
    pool = example_candidate_pool(
        example_problem_ids(192), rng.random((192, 4)), example_edis_per_bin([3] * 64, suite_size=64).tolist()
    )
    a_series_selector = SunnbearASuiteSelector(
        edi_bin_mapping=EXAMPLE_EDI_BIN_MAPPING,
        seed=1,
        iterations_per_worker_by_suite_size=EXAMPLE_SELECTION_ITERATIONS_PER_WORKER_BY_SUITE_SIZE,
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
    """A fake max-div solver selects the first 66 items of a search for a suite of 64, which are all candidates, so the
    selection holds no stand-in, and the check after the search stops the pipeline."""
    # --- arrange ----------------------
    monkeypatch.setattr(PARALLEL_SOLVER_BUILDER_PATH, FirstItemsSolverBuilder)
    rng = np.random.default_rng(seed=13)
    pool = example_candidate_pool(
        example_problem_ids(192), rng.random((192, 4)), example_edis_per_bin([3] * 64, suite_size=64).tolist()
    )
    selector = _b_series_selector([pool.subset(pool.feature_matrix.problem_ids[:64])])

    # --- act / assert -----------------
    with pytest.raises(
        PipelineStopError, match=r"^The selection holds 66 candidates, where the search asked for 64\.$"
    ):
        selector.select_suite_details(pool, largest_suite_size=64)
