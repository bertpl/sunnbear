"""These tests check `SuiteSelector` and its subclasses, which select the suites of a series by max-div:

- `select_diverse_problem_ids` stops the pipeline when the selection misses a required candidate, refuses a pool too
  small for the selection, and reports each finished search;
- a selector of the a-series records each suite's EDI bins with its test problems per bin, and turns the bins into
  constraints: 1 per quota, and 1 more per bin of a merged bin that holds candidates;
- its suite holds 1 test problem in every bin that holds a candidate, and each merged bin holds its quota;
- the suite of the b-series lies outside the a-series suite, and its bins count only its own candidates;
- a selection repeated with the same arguments selects the same suite;
- the score of the a-series and the b-series is the geometric mean separation under the formula-scaled L1 distance,
  and the score of the pub-series holds the separations under the L1 distance and those of the EDIs;
- the selection details hold the separations of the suite's test problems;
- the pub-series' distance over the feature columns is the L1 distance that leaves the EDI column out;
- `list_search_candidate_counts` gives the number of the series' candidates for the search of the largest suite, and
  the size of the next larger suite for the search of each smaller suite;
- the pub-series' selector keeps only the candidates of category 1, and selects without bins;
- each built-in series has 1 selector class.
"""

from types import SimpleNamespace

import numpy as np
import pytest

from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES
from sunnbear._core.benchmark.suites.pipeline.core import PipelineStopError
from sunnbear._core.benchmark.suites.pipeline.diversity_features import FeatureMatrix
from sunnbear._core.benchmark.suites.pipeline.selection import (
    CandidatePool,
    PublicationsSuiteSelector,
    SuiteEdiBinInfo,
    SuiteSeparationInfo,
    SunnbearASuiteSelector,
    SunnbearBSuiteSelector,
)
from sunnbear._core.benchmark.suites.pipeline.selection.publications_suite_selector import (
    l1_distance_over_leading_columns,
)
from sunnbear._core.problems.core import ProblemId
from tests.benchmark.suites.pipeline.example_states import (
    EXAMPLE_EDI_BIN_MAPPING,
    example_edis_per_bin,
    example_problem_ids,
)

# Each max-div worker runs this many iterations per candidate of the small pools of these tests; this many iterations
# are enough to meet every constraint that can be met.
_ITERATIONS_PER_CANDIDATE = 20
_EDI_BIN_MAPPING = EXAMPLE_EDI_BIN_MAPPING
_STAND_IN_SOLVER_BUILDER_PATH = (
    "sunnbear._core.benchmark.suites.pipeline.selection.suite_selector.ParallelMaxDivSolverBuilder"
)


class _FirstCandidatesSolverBuilder:
    """`_FirstCandidatesSolverBuilder` stands in for max-div's solver builder, and selects the first k candidates."""

    def __init__(self, max_div_problem: object) -> None:
        """Keep the problem, whose `k` sets the number of candidates to select."""
        self.max_div_problem = max_div_problem

    def with_seed(self, seed: int) -> "_FirstCandidatesSolverBuilder":
        """Return the builder, which ignores the seed."""
        return self

    def with_workers(self, target_duration: object, n_workers: int) -> "_FirstCandidatesSolverBuilder":
        """Return the builder, which ignores the iterations and the workers."""
        return self

    def build(self) -> "_FirstCandidatesSolverBuilder":
        """Return the builder, which also acts as its solver."""
        return self

    def solve(self, verbosity: object) -> SimpleNamespace:
        """Return a solution that selects the first k candidates."""
        return SimpleNamespace(i_selected=list(range(self.max_div_problem.k)))


def _a_series_selector(*, seed: int, on_search_finish=None) -> SunnbearASuiteSelector:
    """Return a selector of the a-series, whose suites take their EDI bins from `_EDI_BIN_MAPPING`."""
    return SunnbearASuiteSelector(
        edi_bin_mapping=_EDI_BIN_MAPPING,
        seed=seed,
        iterations_per_candidate=_ITERATIONS_PER_CANDIDATE,
        on_search_finish=on_search_finish,
    )


def _example_pool(edis: list[float], *, seed: int) -> CandidatePool:
    """Return a pool of 1 example candidate per EDI of `edis`, with random features in 4 columns."""
    rng = np.random.default_rng(seed=seed)
    return CandidatePool(
        feature_matrix=FeatureMatrix(
            problem_ids=tuple(example_problem_ids(len(edis))), values=rng.random((len(edis), 4))
        ),
        edis=np.array(edis),
        n_bisection_fevals=40,
    )


def _example_pool_with_published_candidates(n_other_candidates: int, n_published_candidates: int) -> CandidatePool:
    """Return a pool of `n_other_candidates` candidates of formula 99.1, then `n_published_candidates` of category 1.

    The candidates of category 1 are of formula 1.900, which no catalog holds.
    """
    problem_ids = example_problem_ids(n_other_candidates) + example_problem_ids(
        n_published_candidates, category_number=1, formula_index=900
    )
    return CandidatePool(
        feature_matrix=FeatureMatrix(problem_ids=tuple(problem_ids), values=np.zeros((len(problem_ids), 2))),
        edis=np.full(len(problem_ids), 5.0),
        n_bisection_fevals=40,
    )


def test_a_selection_that_misses_a_required_candidate_stops_the_pipeline(monkeypatch):
    """The last 8 of 32 candidates are required, and a stand-in for max-div's solver selects the first 24, so the check
    after the selection stops the pipeline, and the message counts the missed candidates."""
    # --- arrange ----------------------
    monkeypatch.setattr(_STAND_IN_SOLVER_BUILDER_PATH, _FirstCandidatesSolverBuilder)
    pool = _example_pool([5.0] * 32, seed=5)

    # --- act / assert -----------------
    with pytest.raises(PipelineStopError, match=r"^The selection misses 8 of the 8 required candidates\.$"):
        _a_series_selector(seed=1).select_diverse_problem_ids(
            pool, selection_size=16, required_problem_ids=pool.feature_matrix.problem_ids[24:]
        )


def test_a_pool_too_small_for_the_selection_is_refused():
    """A pool of 20 candidates, 8 of them required, leaves 12 for a selection of 16, and `select_diverse_problem_ids`
    refuses it."""
    # --- arrange ----------------------
    pool = _example_pool([5.0] * 20, seed=5)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"^A pool of 12 candidates that are not required cannot fill a selection"):
        _a_series_selector(seed=1).select_diverse_problem_ids(
            pool, selection_size=16, required_problem_ids=pool.feature_matrix.problem_ids[:8]
        )


def test_the_selection_details_record_the_bins_and_the_test_problems_per_bin(monkeypatch):
    """Of 96 candidates, 3 in each of the first 32 bins, a stand-in for max-div's solver selects the first 64. The
    selection details record the pool's candidates per bin, the merged bins of tiers C and D, which hold no candidate,
    and the 3 test problems of each of the first 21 bins and the 1 of the 22nd."""
    # --- arrange ----------------------
    monkeypatch.setattr(_STAND_IN_SOLVER_BUILDER_PATH, _FirstCandidatesSolverBuilder)
    pool = _example_pool(example_edis_per_bin([3] * 32 + [0] * 32, suite_size=64).tolist(), seed=5)

    # --- act --------------------------
    [selection_details] = _a_series_selector(seed=1).select_suite_details(pool, largest_suite_size=64)

    # --- assert -----------------------
    assert selection_details.benchmark_suite.problem_ids == pool.feature_matrix.problem_ids[:64]
    assert selection_details.separation_info == SuiteSeparationInfo.from_candidate_pool(
        pool.subset(pool.feature_matrix.problem_ids[:64])
    )
    assert selection_details.edi_bin_info == SuiteEdiBinInfo(
        suite_size=64,
        merged_bin_ranges=((32, 48), (48, 64)),
        n_candidates_per_bin=(3,) * 32 + (0,) * 32,
        n_test_problems_per_bin=(3,) * 21 + (1,) + (0,) * 42,
    )


def test_the_bin_constraints_hold_1_per_quota_and_1_per_bin_with_candidates_of_a_merged_bin():
    """In a suite of 64, the pool holds 1 candidate per bin, except in the first 4 bins, which hold 0, 0, 1 and 5, and
    in tier D, which holds 2 candidates in its first bin only.

    The constraints are, in the order of the bins:

    - the merged bin of the first 4 bins: exactly 4 of its 6 candidates, and at least 1 of each of its 2 bins that hold
      candidates;
    - each of the 44 single bins of tiers A, B and C: exactly its 1 candidate;
    - the merged bin of tier D, with a quota of 16: both its candidates, and at least 1 candidate of its first
      bin, the only one that holds candidates.
    """
    # --- arrange ----------------------
    pool = _example_pool(example_edis_per_bin([0, 0, 1, 5] + [1] * 44 + [2] + [0] * 15, suite_size=64).tolist(), seed=5)
    selector = _a_series_selector(seed=1)
    pool_bin_indices = _EDI_BIN_MAPPING.compute_bin_indices(pool.edis, suite_size=64)
    edi_bin_info = SuiteEdiBinInfo.from_pool_bin_indices(suite_size=64, pool_bin_indices=pool_bin_indices)

    # --- act --------------------------
    constraints = selector._build_bin_constraints(
        edi_bin_info, pool_bin_indices=pool_bin_indices, pool_rows=range(len(pool_bin_indices))
    )

    # --- assert -----------------------
    assert [(sorted(c.int_set), c.min_count, c.max_count) for c in constraints] == [
        ([0, 1, 2, 3, 4, 5], 4, 4),
        ([0], 1, 1),
        ([1, 2, 3, 4, 5], 1, 5),
        *(([row], 1, 1) for row in range(6, 50)),
        ([50, 51], 2, 16),
        ([50, 51], 1, 2),
    ]


@pytest.mark.only_with_numba_jit
def test_a_suite_holds_1_test_problem_per_bin_with_candidates_and_each_merged_bin_holds_its_quota():
    """max-div's suite of 64 holds 1 test problem in each single bin, and 2 in each bin that is merged with a bin
    without candidates, so every merged bin holds its quota of 2."""
    # --- arrange ----------------------
    n_candidates_per_bin = [3] * 64
    for empty_bin, pair_neighbor in ((0, 1), (7, 6), (63, 62)):
        n_candidates_per_bin[empty_bin], n_candidates_per_bin[pair_neighbor] = 0, 6
    pool = _example_pool(example_edis_per_bin(n_candidates_per_bin, suite_size=64).tolist(), seed=8)

    # --- act --------------------------
    [selection_details] = _a_series_selector(seed=1).select_suite_details(pool, largest_suite_size=64)

    # --- assert -----------------------
    n_test_problems_expected = [1] * 64
    for empty_bin, pair_neighbor in ((0, 1), (7, 6), (63, 62)):
        n_test_problems_expected[empty_bin], n_test_problems_expected[pair_neighbor] = 0, 2
    edi_bin_info = selection_details.edi_bin_info
    assert edi_bin_info.merged_bin_ranges == ((0, 2), (6, 8), (62, 64))
    assert edi_bin_info.n_test_problems_per_bin == tuple(n_test_problems_expected)
    assert sum(edi_bin_info.count_bins_without_test_problem_per_tier().values()) == 3


@pytest.mark.only_with_numba_jit
def test_the_b_series_suite_lies_outside_the_a_series_suite_and_counts_its_own_candidates():
    """The pool holds 3 candidates per bin of a suite of 64. The a-series suite takes 1 per bin, so the bins of the
    b-series suite count the other 2 candidates per bin, and the b-series suite holds 1 of them per bin."""
    # --- arrange ----------------------
    pool = _example_pool(example_edis_per_bin([3] * 64, suite_size=64).tolist(), seed=11)
    [a_series_details] = _a_series_selector(seed=1).select_suite_details(pool, largest_suite_size=64)
    b_series_selector = SunnbearBSuiteSelector(
        a_series_suites=[a_series_details.benchmark_suite],
        edi_bin_mapping=_EDI_BIN_MAPPING,
        seed=1,
        iterations_per_candidate=_ITERATIONS_PER_CANDIDATE,
    )

    # --- act --------------------------
    [b_series_details] = b_series_selector.select_suite_details(pool, largest_suite_size=64)

    # --- assert -----------------------
    a_series_problem_id_set = set(a_series_details.benchmark_suite.problem_ids)
    assert len(b_series_details.benchmark_suite.problem_ids) == 64
    assert not a_series_problem_id_set & set(b_series_details.benchmark_suite.problem_ids)
    assert b_series_details.edi_bin_info == SuiteEdiBinInfo(
        suite_size=64, merged_bin_ranges=(), n_candidates_per_bin=(2,) * 64, n_test_problems_per_bin=(1,) * 64
    )


@pytest.mark.only_with_numba_jit
def test_2_selections_with_the_same_arguments_are_the_same():
    """Repeating a selection with the same seed selects the same suite, because max-div's workers search on a budget
    of iterations, so they exchange their best selections at the same iteration counts in both selections."""
    # --- arrange ----------------------
    pool = _example_pool(example_edis_per_bin([3] * 64, suite_size=64).tolist(), seed=10)

    # --- act --------------------------
    all_selection_details = [
        _a_series_selector(seed=3).select_suite_details(pool, largest_suite_size=64) for _ in range(2)
    ]

    # --- assert -----------------------
    assert all_selection_details[0] == all_selection_details[1]


@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize(
    "selector_cls, formula_ids, edis, diversity_expected",
    [
        # The L1 separations are 1, 1 and 2, and the 3 formulas are unrelated, so the score is 2^(1/3); the EDIs do
        # not enter the score.
        pytest.param(SunnbearASuiteSelector, ["f1.1.1", "f2.1.1", "f99.1"], [1.0, 4.0, 4.0], 2 ** (1 / 3), id="sb_a"),
        pytest.param(SunnbearBSuiteSelector, ["f1.1.1", "f2.1.1", "f99.1"], [1.0, 4.0, 4.0], 2 ** (1 / 3), id="sb_b"),
        # The 3 candidates share 1 formula, so every distance, and the score, is half as large as under the L1 distance.
        pytest.param(SunnbearASuiteSelector, ["f99.1"] * 3, [1.0, 4.0, 4.0], 2 ** (1 / 3) / 2, id="sb_a_1_formula"),
        # The separations are 1, 1 and 2 under both distances, so each geometric mean, and the score, is 2^(1/3); the
        # shared formula does not enter the score.
        pytest.param(PublicationsSuiteSelector, ["f99.1"] * 3, [1.0, 2.0, 8.0], 2 ** (1 / 3), id="pub"),
        # The last 2 candidates share their EDI, so their separation along the EDIs is 0, and so is the score.
        pytest.param(PublicationsSuiteSelector, ["f99.1"] * 3, [1.0, 4.0, 4.0], 0.0, id="pub_equal_edis"),
    ],
)
def test_the_diversity_score_follows_the_objective_of_the_series(selector_cls, formula_ids, edis, diversity_expected):
    """The score of 3 candidates, at 0, 1 and 3 on 1 feature, is the geometric mean of their distances to their nearest
    other candidate: under the formula-scaled L1 distance for the a-series and the b-series, and for the pub-series
    the geometric mean of that score under the L1 distance and under the distance between the log2 of the EDIs."""
    # --- arrange ----------------------
    problem_ids = tuple(
        ProblemId.from_string(f"{formula_id}[p={idx + 1}]") for idx, formula_id in enumerate(formula_ids)
    )
    pool = CandidatePool(
        feature_matrix=FeatureMatrix(problem_ids=problem_ids, values=np.array([[0.0], [1.0], [3.0]])),
        edis=np.array(edis),
        n_bisection_fevals=40,
    )

    # --- act / assert -----------------
    assert selector_cls.compute_diversity_score(pool) == pytest.approx(diversity_expected, rel=1e-6)


def test_the_feature_distance_is_the_l1_distance_over_the_leading_columns():
    """Over the first 4 of 5 columns, the distance equals the L1 distance between the vectors without their last
    column."""
    # --- arrange ----------------------
    rng = np.random.default_rng(seed=6)
    a, b = rng.random(5).astype(np.float32), rng.random(5).astype(np.float32)

    # --- act --------------------------
    distance = l1_distance_over_leading_columns(a, b, 4)

    # --- assert -----------------------
    assert distance == pytest.approx(np.abs(a[:4].astype(np.float64) - b[:4]).sum(), rel=1e-6)


def test_the_selector_reports_each_finished_search_with_its_number_of_candidates(monkeypatch):
    """A selector calls `on_search_finish` once per search, with the number of candidates of the search's pool."""
    # --- arrange ----------------------
    monkeypatch.setattr(_STAND_IN_SOLVER_BUILDER_PATH, _FirstCandidatesSolverBuilder)
    pool = _example_pool([5.0] * 28, seed=5)
    finished_search_candidate_counts = []

    # --- act --------------------------
    _a_series_selector(seed=1, on_search_finish=finished_search_candidate_counts.append).select_diverse_problem_ids(
        pool, selection_size=16
    )

    # --- assert -----------------------
    assert finished_search_candidate_counts == [28]


@pytest.mark.parametrize(
    "selector_cls, n_other_candidates, n_published_candidates, largest_suite_size, candidate_counts_expected",
    [
        pytest.param(SunnbearASuiteSelector, 300, 0, 64, [300], id="smallest_size_only"),
        pytest.param(SunnbearBSuiteSelector, 900, 100, 256, [1000, 256, 128], id="3_sizes"),
        pytest.param(PublicationsSuiteSelector, 20, 140, 128, [140, 128], id="pub_series"),
    ],
)
def test_the_search_candidate_counts_follow_the_series_candidates_and_the_suite_sizes(
    selector_cls, n_other_candidates, n_published_candidates, largest_suite_size, candidate_counts_expected
):
    """`list_search_candidate_counts` gives the number of the series' candidates for the search of the largest suite,
    and the size of the next larger suite for the search of each smaller suite that the series declares."""
    # --- arrange ----------------------
    pool = _example_pool_with_published_candidates(n_other_candidates, n_published_candidates)

    # --- act / assert -----------------
    assert (
        selector_cls.list_search_candidate_counts(pool, largest_suite_size=largest_suite_size)
        == candidate_counts_expected
    )


def test_the_pub_series_selector_keeps_only_the_candidates_of_category_1():
    """Of 5 candidates of formula 99.1 and 3 of category 1, the pool of the pub-series holds the 3, in their order,
    and the pool of the a-series holds all 8."""
    # --- arrange ----------------------
    pool = _example_pool_with_published_candidates(5, 3)

    # --- act / assert -----------------
    pub_series_pool = PublicationsSuiteSelector.build_series_candidate_pool(pool)
    assert pub_series_pool.feature_matrix.problem_ids == pool.feature_matrix.problem_ids[5:]
    assert SunnbearASuiteSelector.build_series_candidate_pool(pool) is pool


def test_each_built_in_series_has_1_selector_class():
    """The selector classes of the a-series, the b-series and the pub-series name the built-in series, in the order of
    `BUILT_IN_SERIES`."""
    # --- act / assert -----------------
    selector_classes = (SunnbearASuiteSelector, SunnbearBSuiteSelector, PublicationsSuiteSelector)
    assert tuple(selector_cls.series for selector_cls in selector_classes) == BUILT_IN_SERIES


def test_the_pub_series_selector_selects_without_bins(monkeypatch):
    """A stand-in for max-div's solver selects the first 64 of the 70 candidates of category 1, and the selection
    details of `pub-64` hold no bins."""
    # --- arrange ----------------------
    monkeypatch.setattr(_STAND_IN_SOLVER_BUILDER_PATH, _FirstCandidatesSolverBuilder)
    pool = _example_pool_with_published_candidates(10, 70)
    selector = PublicationsSuiteSelector(seed=1, iterations_per_candidate=_ITERATIONS_PER_CANDIDATE)

    # --- act --------------------------
    [selection_details] = selector.select_suite_details(pool, largest_suite_size=64)

    # --- assert -----------------------
    suite_test_problems = pool.subset(selection_details.benchmark_suite.problem_ids)
    assert selection_details.separation_info == SuiteSeparationInfo.from_candidate_pool(suite_test_problems)
    assert selection_details.benchmark_suite.name == "pub-64"
    assert selection_details.benchmark_suite.problem_ids == pool.feature_matrix.problem_ids[10:74]
    assert selection_details.edi_bin_info is None
