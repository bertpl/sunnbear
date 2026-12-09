"""These tests check `SuiteSelector` and its subclasses, which select the suites of a series by max-div:

- `select_diverse_problem_ids` records a quota that max-div's selection misses, and stops the pipeline when the
  selection misses a required candidate;
- with required candidates, its selection holds all of them, and the others meet the quotas;
- when a group holds fewer candidates than its quota, max-div returns a full selection that comes closest to the quotas;
- 2 calls of `select_diverse_problem_ids` with the same arguments select the same candidates;
- `select_diverse_problem_ids` refuses a pool too small for the selection, and reports each finished search;
- `compute_diversity_score` gives the geometric mean of the candidates' separations under both distances;
- the distance over the feature columns is the L1 distance that leaves the EDI column out;
- `list_search_candidate_counts` gives the number of the series' candidates for the search of the largest suite, and
  the size of the next larger suite for the search of each smaller suite;
- the pub-series' selector keeps only the candidates of category 1;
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
    DifficultyTier,
    PublicationsSuiteSelector,
    QuotaFulfillment,
    SunnbearASuiteSelector,
    SunnbearBSuiteSelector,
)
from sunnbear._core.benchmark.suites.pipeline.selection.suite_selector import l1_distance_over_leading_columns
from tests.benchmark.suites.pipeline.example_states import example_problem_ids

# Each max-div worker runs this many iterations per candidate of the small pools of these tests; this many iterations
# are enough to meet every quota that can be met.
_ITERATIONS_PER_CANDIDATE = 20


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
    """Return a selector of the a-series, whose quotas give each difficulty tier a quarter of a selection."""
    return SunnbearASuiteSelector(
        seed=seed, iterations_per_candidate=_ITERATIONS_PER_CANDIDATE, on_search_finish=on_search_finish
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


def test_a_selection_that_misses_a_quota_records_the_miss(monkeypatch):
    """A stand-in for max-div's solver selects the first 16 of 28 candidates, all of tier A, so the fulfillments record
    16 candidates of A and none of the other tiers; no candidate is of tier D, so its quota has no constraint.

    max-div itself returns a selection that meets every quota that can be met, so only a stand-in returns this one.
    """
    # --- arrange ----------------------
    monkeypatch.setattr(
        "sunnbear._core.benchmark.suites.pipeline.selection.suite_selector.ParallelMaxDivSolverBuilder",
        _FirstCandidatesSolverBuilder,
    )
    pool = _example_pool([5.0] * 16 + [15.0] * 6 + [30.0] * 6, seed=5)

    # --- act --------------------------
    selected_problem_ids, quota_fulfillments = _a_series_selector(seed=1).select_diverse_problem_ids(
        pool,
        selection_size=16,
    )

    # --- assert -----------------------
    assert selected_problem_ids == pool.feature_matrix.problem_ids[:16]
    assert quota_fulfillments == tuple(
        QuotaFulfillment(group_label=label, min_count=4, max_count=4, n_selected_in_group=n_selected_in_group)
        for label, n_selected_in_group in (("A", 16), ("B", 0), ("C", 0), ("D", 0))
    )


def test_a_selection_that_misses_a_required_candidate_stops_the_pipeline(monkeypatch):
    """The last 8 of 32 candidates are required, and a stand-in for max-div's solver selects the first 24, so the check
    after the selection stops the pipeline, and the message counts the missed candidates."""
    # --- arrange ----------------------
    monkeypatch.setattr(
        "sunnbear._core.benchmark.suites.pipeline.selection.suite_selector.ParallelMaxDivSolverBuilder",
        _FirstCandidatesSolverBuilder,
    )
    pool = _example_pool([5.0] * 6 + [15.0] * 6 + [30.0] * 6 + [60.0] * 6 + [5.0] * 8, seed=5)
    required_problem_ids = pool.feature_matrix.problem_ids[24:]

    # --- act / assert -----------------
    with pytest.raises(PipelineStopError, match=r"^The selection misses 8 of the 8 required candidates\.$"):
        _a_series_selector(seed=1).select_diverse_problem_ids(
            pool,
            selection_size=16,
            required_problem_ids=required_problem_ids,
        )


@pytest.mark.only_with_numba_jit
def test_a_selection_with_required_candidates_holds_them_and_meets_the_quotas_over_the_others():
    """Of 64 candidates, 16 are required and the other 48 hold 12 of each tier; max-div's selection holds the 16
    required candidates and 4 of each tier of the others, so every quota is met."""
    # --- arrange ----------------------
    rng = np.random.default_rng(seed=7)
    edis = [*rng.uniform(4.0, 80.0, size=16), *(edi for edi in (5.0, 15.0, 30.0, 60.0) for _ in range(12))]
    pool = _example_pool(edis, seed=8)
    required_problem_ids = pool.feature_matrix.problem_ids[:16]

    # --- act --------------------------
    selected_problem_ids, quota_fulfillments = _a_series_selector(seed=1).select_diverse_problem_ids(
        pool,
        selection_size=16,
        required_problem_ids=required_problem_ids,
    )

    # --- assert -----------------------
    assert len(selected_problem_ids) == 32
    assert set(required_problem_ids) <= set(selected_problem_ids)
    assert quota_fulfillments == tuple(
        QuotaFulfillment(group_label=tier.value, min_count=4, max_count=4, n_selected_in_group=4)
        for tier in DifficultyTier
    )


@pytest.mark.only_with_numba_jit
def test_2_selections_with_the_same_arguments_are_the_same():
    """Repeating a call with the same seed selects the same candidates, because max-div's workers search on a budget of
    iterations, so they exchange their best selections at the same iteration counts in both calls."""
    # --- arrange ----------------------
    pool = _example_pool([5.0] * 12 + [15.0] * 12 + [30.0] * 12 + [60.0] * 12, seed=10)

    # --- act --------------------------
    selections = [
        _a_series_selector(seed=3).select_diverse_problem_ids(
            pool,
            selection_size=16,
        )
        for _ in range(2)
    ]

    # --- assert -----------------------
    assert selections[0] == selections[1]


@pytest.mark.only_with_numba_jit
def test_a_group_with_too_few_candidates_misses_its_quota_and_the_selection_stays_full():
    """Only 3 of 39 candidates are of tier D, under a quota of 4 in a selection of 16; max-div selects all 3 of them,
    and fills the other 13 places from the other tiers, each with at least its quota of 4."""
    # --- arrange ----------------------
    pool = _example_pool([5.0] * 12 + [15.0] * 12 + [30.0] * 12 + [60.0] * 3, seed=9)

    # --- act --------------------------
    selected_problem_ids, quota_fulfillments = _a_series_selector(seed=1).select_diverse_problem_ids(
        pool,
        selection_size=16,
    )

    # --- assert -----------------------
    n_selected_by_label = {f.group_label: f.n_selected_in_group for f in quota_fulfillments}
    assert len(selected_problem_ids) == 16
    assert n_selected_by_label["D"] == 3
    assert all(n_selected_by_label[label] >= 4 for label in "ABC")
    assert sum(n_selected_by_label.values()) == 16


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


@pytest.mark.only_with_numba_jit
@pytest.mark.parametrize(
    "features, edis, diversity_expected",
    [
        # The separations are 1, 1 and 2 under both distances, so each geometric mean, and the score, is 2^(1/3).
        pytest.param([[0.0], [1.0], [3.0]], [1.0, 2.0, 8.0], 2 ** (1 / 3), id="separate"),
        # The last 2 candidates share their EDI, so their separation along the EDIs is 0, and so is the score.
        pytest.param([[0.0], [1.0], [3.0]], [1.0, 4.0, 4.0], 0.0, id="equal_edis"),
    ],
)
def test_the_diversity_score_is_the_geomean_of_the_separations_under_both_distances(features, edis, diversity_expected):
    """The score of 3 candidates is the geometric mean, over the feature distance and the distance between the log2 of
    the EDIs, of the geometric mean of the candidates' distances to their nearest other candidate."""
    # --- arrange ----------------------
    pool = CandidatePool(
        feature_matrix=FeatureMatrix(problem_ids=tuple(example_problem_ids(3)), values=np.array(features)),
        edis=np.array(edis),
        n_bisection_fevals=40,
    )

    # --- act / assert -----------------
    assert SunnbearASuiteSelector.compute_diversity_score(pool) == pytest.approx(diversity_expected, rel=1e-6)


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
    monkeypatch.setattr(
        "sunnbear._core.benchmark.suites.pipeline.selection.suite_selector.ParallelMaxDivSolverBuilder",
        _FirstCandidatesSolverBuilder,
    )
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
