"""These tests check `SuiteSelector` and its subclasses, which select the suites of a series by max-div:

- `select_diverse_problem_ids` refuses a pool too small for the selection, and reports each finished search with its
  `SearchTiming`;
- the iterations per worker that `compute_iterations_per_worker_by_suite_size` gives for a number of hours make the
  series' searches take those hours, up to 1 % more, as estimated by the class's `SearchTimeEstimator`, and give each
  search at least `min_search_share_of_series_hours` of those hours;
- each selector class of a series sets its number of workers and its `SearchTimeEstimator` together, and its
  estimator has constants for exactly the suite sizes of its series;
- a selector of the a-series records each suite's EDI bins with its test problems per bin, and turns the bins into
  constraints: 1 per quota, and 1 more per bin of a merged bin that holds candidates;
- its suite holds 1 test problem in every bin that holds a candidate, and each merged bin holds its quota, also when
  max-div stores the distances with 16 bits;
- a search uses the storage type that `distance_storage_type_by_suite_size` holds for its suite size, and lets max-div
  choose one if the mapping does not hold that size; only the search for the a-series' suite of 1024 sets a storage
  type;
- a selection repeated with the same arguments selects the same suite;
- the score of the a-series is the geometric mean separation under the formula-scaled L1 distance, and the score of
  the pub-series holds the separations under the L1 distance and those of the EDIs;
- the selection details hold the separations of the suite's test problems;
- the pub-series' distance over the feature columns is the L1 distance that leaves the EDI column out;
- `count_search_candidates_by_suite_size` gives the number of the series' candidates for the search of the largest
  suite, and the size of the next larger suite for the search of each smaller suite;
- the pub-series' selector keeps only the candidates of category 1, and selects without bins;
- each built-in series has 1 selector class.
"""

import numpy as np
import pytest
from max_div.solver import DistanceStorageType

from sunnbear._core.benchmark.suites.benchmark_suite import BUILT_IN_SERIES
from sunnbear._core.benchmark.suites.pipeline.selection import (
    CandidatePool,
    PublicationsSuiteSelector,
    SearchTimeConstants,
    SearchTimeConstantsByPoolSize,
    SearchTimeEstimator,
    SuiteEdiBinInfo,
    SuiteSeparationInfo,
    SunnbearASuiteSelector,
    SunnbearBSuiteSelector,
)
from sunnbear._core.benchmark.suites.pipeline.selection.publications_suite_selector import (
    l1_distance_over_leading_columns,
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
)

_ITERATIONS_PER_WORKER_BY_SUITE_SIZE = EXAMPLE_SELECTION_ITERATIONS_PER_WORKER_BY_SUITE_SIZE
_SELECTOR_CLASSES = (SunnbearASuiteSelector, SunnbearBSuiteSelector, PublicationsSuiteSelector)
_EDI_BIN_MAPPING = EXAMPLE_EDI_BIN_MAPPING


def _a_series_selector(*, seed: int, on_search_start=None, on_search_finish=None) -> SunnbearASuiteSelector:
    """Return a selector of the a-series, whose suites take their EDI bins from `_EDI_BIN_MAPPING`."""
    return SunnbearASuiteSelector(
        edi_bin_mapping=_EDI_BIN_MAPPING,
        seed=seed,
        iterations_per_worker_by_suite_size=_ITERATIONS_PER_WORKER_BY_SUITE_SIZE,
        on_search_start=on_search_start,
        on_search_finish=on_search_finish,
    )


# Each entry builds a selector of 1 class with the settings of these tests.
_SELECTOR_BUILDERS = {
    SunnbearASuiteSelector: lambda: _a_series_selector(seed=1),
    PublicationsSuiteSelector: lambda: PublicationsSuiteSelector(
        seed=1, iterations_per_worker_by_suite_size=_ITERATIONS_PER_WORKER_BY_SUITE_SIZE
    ),
}


def _example_pool(edis: list[float], *, seed: int) -> CandidatePool:
    """Return a pool of 1 example candidate per EDI of `edis`, with random features in 4 columns."""
    rng = np.random.default_rng(seed=seed)
    return example_candidate_pool(example_problem_ids(len(edis)), rng.random((len(edis), 4)), edis)


def _example_pool_with_published_candidates(n_other_candidates: int, n_published_candidates: int) -> CandidatePool:
    """Return a pool of `n_other_candidates` candidates of formula 99.1, then `n_published_candidates` of category 1.

    The candidates of category 1 are of formula 1.900, which no catalog holds.
    """
    problem_ids = example_problem_ids(n_other_candidates) + example_problem_ids(
        n_published_candidates, category_number=1, formula_index=900
    )
    return example_candidate_pool(problem_ids, np.zeros((len(problem_ids), 2)))


def test_a_pool_too_small_for_the_selection_is_refused():
    """A pool of 12 candidates cannot fill a selection of 16, and `select_diverse_problem_ids` refuses it."""
    # --- arrange ----------------------
    pool = _example_pool([5.0] * 12, seed=5)

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"^A pool of 12 candidates cannot fill a selection of 16\.$"):
        _a_series_selector(seed=1).select_diverse_problem_ids(pool, selection_size=16)


def test_the_selection_details_record_the_bins_and_the_test_problems_per_bin(monkeypatch):
    """Of 96 candidates, 3 in each of the first 32 bins, a stand-in for max-div's solver selects the first 64. The
    selection details record the pool's candidates per bin, the merged bins of tiers C and D, which hold no candidate,
    and the 3 test problems of each of the first 21 bins and the 1 of the 22nd."""
    # --- arrange ----------------------
    monkeypatch.setattr(PARALLEL_SOLVER_BUILDER_PATH, FirstItemsSolverBuilder)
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
    constraints = selector._build_bin_constraints(edi_bin_info, pool_bin_indices)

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
@pytest.mark.parametrize("storage_type", [DistanceStorageType.AUTO, DistanceStorageType.FULL_MATRIX_16BIT])
def test_a_suite_holds_1_test_problem_per_bin_with_candidates_and_each_merged_bin_holds_its_quota(
    monkeypatch, storage_type
):
    """max-div's suite of 64 holds 1 test problem in each single bin, and 2 in each bin that is merged with a bin
    without candidates, so every merged bin holds its quota of 2, also when the distances are stored with 16 bits."""
    # --- arrange ----------------------
    monkeypatch.setattr(SunnbearASuiteSelector, "distance_storage_type_by_suite_size", {64: storage_type})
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
        # The 3 candidates share 1 formula, so every distance, and the score, is 1/e times that under the L1 distance.
        pytest.param(SunnbearASuiteSelector, ["f99.1"] * 3, [1.0, 4.0, 4.0], 2 ** (1 / 3) / np.e, id="sb_a_1_formula"),
        # The separations are 1, 1 and 2 under both distances, so each geometric mean, and the score, is 2^(1/3); the
        # shared formula does not enter the score.
        pytest.param(PublicationsSuiteSelector, ["f99.1"] * 3, [1.0, 2.0, 8.0], 2 ** (1 / 3), id="pub"),
        # The last 2 candidates share their EDI, so their separation along the EDIs is 0, and so is the score.
        pytest.param(PublicationsSuiteSelector, ["f99.1"] * 3, [1.0, 4.0, 4.0], 0.0, id="pub_equal_edis"),
    ],
)
def test_the_diversity_score_follows_the_objective_of_the_series(selector_cls, formula_ids, edis, diversity_expected):
    """The score of 3 candidates, at 0, 1 and 3 on 1 feature, is the geometric mean of their distances to their nearest
    other candidate: under the formula-scaled L1 distance for the a-series, and for the pub-series the geometric mean
    of that score under the L1 distance and under the distance between the log2 of the EDIs."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids_of_formulas(formula_ids)
    pool = example_candidate_pool(problem_ids, np.array([[0.0], [1.0], [3.0]]), edis)

    # --- act / assert -----------------
    selector = _SELECTOR_BUILDERS[selector_cls]()
    assert selector.compute_diversity_score(pool) == pytest.approx(diversity_expected, rel=1e-6)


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


def test_the_selector_reports_each_search_at_its_start_and_with_its_timing_at_its_end(monkeypatch):
    """A selector calls `on_search_start` before each search with its suite and modeled seconds, and `on_search_finish`
    after it, with a `SearchTiming` that holds the search's suite, candidates, workers and iterations per worker, its
    measured seconds, and the estimate of its class's `SearchTimeEstimator` for the search's suite size and number of
    candidates."""
    # --- arrange ----------------------
    monkeypatch.setattr(PARALLEL_SOLVER_BUILDER_PATH, FirstItemsSolverBuilder)
    search_time_estimator = SearchTimeEstimator(
        constants_by_suite_size={
            16: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=0.5, sec_per_candidate=1e-5))
        }
    )
    monkeypatch.setattr(SunnbearASuiteSelector, "search_time_estimator", search_time_estimator)
    pool = _example_pool([5.0] * 28, seed=5)
    search_events = []

    # --- act --------------------------
    _a_series_selector(
        seed=1,
        on_search_start=lambda suite_name, modeled_sec: search_events.append((suite_name, modeled_sec)),
        on_search_finish=search_events.append,
    ).select_diverse_problem_ids(pool, selection_size=16)

    # --- assert -----------------------
    [search_start_args, search_timing] = search_events
    assert search_start_args == ("sb-16a", search_timing.modeled_sec)
    iterations_per_worker = _ITERATIONS_PER_WORKER_BY_SUITE_SIZE[16]
    assert (
        search_timing.suite_name,
        search_timing.n_candidates,
        search_timing.n_workers,
        search_timing.iterations_per_worker,
    ) == ("sb-16a", 28, SunnbearASuiteSelector.n_search_workers, iterations_per_worker)
    assert search_timing.measured_sec > 0
    assert search_timing.modeled_sec == pytest.approx(0.5 + 28 * 1e-5 * iterations_per_worker)


@pytest.mark.parametrize(
    "selection_size, storage_type_expected",
    [(64, DistanceStorageType.FULL_MATRIX_16BIT), (128, DistanceStorageType.AUTO)],
)
def test_a_search_uses_the_storage_type_for_its_suite_size_or_lets_max_div_choose(
    monkeypatch, selection_size, storage_type_expected
):
    """With a storage type for suites of 64 only, the search for 64 uses it, and the search for 128 uses max-div's own
    choice."""
    # --- arrange ----------------------
    storage_types = []

    class RecordingSolverBuilder(FirstItemsSolverBuilder):
        """A `RecordingSolverBuilder` records the storage type that it gets."""

        def with_distance_storage(self, storage_type):
            """Record `storage_type`, and return the builder."""
            storage_types.append(storage_type)
            return self

    monkeypatch.setattr(PARALLEL_SOLVER_BUILDER_PATH, RecordingSolverBuilder)
    monkeypatch.setattr(
        SunnbearASuiteSelector, "distance_storage_type_by_suite_size", {64: DistanceStorageType.FULL_MATRIX_16BIT}
    )

    # --- act --------------------------
    _a_series_selector(seed=1).select_diverse_problem_ids(
        _example_pool([5.0] * 128, seed=5), selection_size=selection_size
    )

    # --- assert -----------------------
    assert storage_types == [storage_type_expected]


def test_only_the_search_for_the_largest_suite_of_the_a_series_sets_a_storage_type():
    """The a-series stores the distances of its search for 1024 test problems with 16 bits, and no other search of a
    series sets a storage type."""
    # --- act / assert -----------------
    assert {
        selector_cls: dict(selector_cls.distance_storage_type_by_suite_size) for selector_cls in _SELECTOR_CLASSES
    } == {
        SunnbearASuiteSelector: {1024: DistanceStorageType.FULL_MATRIX_16BIT},
        SunnbearBSuiteSelector: {},
        PublicationsSuiteSelector: {},
    }


@pytest.mark.parametrize(
    "selector_cls, largest_suite_size",
    [
        pytest.param(SunnbearASuiteSelector, 256, id="a_series"),
        pytest.param(SunnbearBSuiteSelector, 256, id="b_series"),
        pytest.param(PublicationsSuiteSelector, 64, id="pub_series"),
    ],
)
def test_the_iterations_per_worker_make_the_series_searches_take_its_hours(selector_cls, largest_suite_size):
    """At the iterations per worker that `compute_iterations_per_worker_by_suite_size` gives for half an hour, the
    estimates of the class's `SearchTimeEstimator` for the series' searches add up to between half an hour and 1 % more
    than half an hour, because each search's iterations are rounded up to 3 significant digits."""
    # --- arrange ----------------------
    pool = _example_pool_with_published_candidates(900, 100)
    selection_hours = 0.5

    # --- act --------------------------
    iterations_per_worker_by_suite_size = selector_cls.compute_iterations_per_worker_by_suite_size(
        pool, largest_suite_size=largest_suite_size, selection_hours=selection_hours
    )

    # --- assert -----------------------
    modeled_sec = selector_cls.estimate_total_search_sec(
        pool, iterations_per_worker_by_suite_size=iterations_per_worker_by_suite_size
    )
    # Floating-point rounding can put the modeled seconds slightly below the hours, so the lower bound allows 1e-6 s
    assert 3600 * selection_hours - 1e-6 <= modeled_sec <= 1.01 * 3600 * selection_hours


def test_each_search_targets_at_least_its_minimum_search_time(monkeypatch):
    """Among 20,100 candidates, the a-series' searches of the suites of 128 and 64 each get 1 % of the series' hours,
    their minimum search time, and the search of the largest suite gets the rest.

    Each of the 3 searches may take up to 1 % more than its share, because its iterations per worker are rounded up to
    3 significant digits.

    If each search's iterations per worker were proportional to its number of candidates, those 2 searches would get
    less than 1 % each under the example constants, which the test sets so that it does not depend on the measured
    constants."""
    # --- arrange ----------------------
    search_time_estimator = SearchTimeEstimator(
        constants_by_suite_size={
            256: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=1.0, sec_per_candidate=2.5e-8)),
            128: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=1.0, sec_per_candidate=4e-7)),
            64: SearchTimeConstantsByPoolSize(SearchTimeConstants(setup_sec=1.0, sec_per_candidate=8e-7)),
        }
    )
    monkeypatch.setattr(SunnbearASuiteSelector, "search_time_estimator", search_time_estimator)
    pool = _example_pool_with_published_candidates(20_000, 100)
    selection_hours = 0.5
    min_search_sec = SunnbearASuiteSelector.min_search_share_of_series_hours * 3600 * selection_hours

    # --- act --------------------------
    iterations_per_worker_by_suite_size = SunnbearASuiteSelector.compute_iterations_per_worker_by_suite_size(
        pool, largest_suite_size=256, selection_hours=selection_hours
    )

    # --- assert -----------------------
    n_candidates_by_suite_size = {256: 20_100, 128: 256, 64: 128}
    modeled_sec_by_suite_size = {
        size: SunnbearASuiteSelector.search_time_estimator.estimate_search_sec(
            size, n_candidates=n_candidates_by_suite_size[size], iterations_per_worker=iterations_per_worker
        )
        for size, iterations_per_worker in iterations_per_worker_by_suite_size.items()
    }
    largest_search_sec = 3600 * selection_hours - 2 * min_search_sec
    assert min_search_sec <= modeled_sec_by_suite_size[128] <= 1.01 * min_search_sec
    assert min_search_sec <= modeled_sec_by_suite_size[64] <= 1.01 * min_search_sec
    assert largest_search_sec <= modeled_sec_by_suite_size[256] <= 1.01 * largest_search_sec


def test_each_selector_class_sets_its_workers_and_its_time_estimator_together():
    """Each selector class of a series sets `n_search_workers` and `search_time_estimator` itself, because the
    estimator's constants hold only for the class's number of workers."""
    # --- act / assert -----------------
    for selector_cls in _SELECTOR_CLASSES:
        assert {"n_search_workers", "search_time_estimator"} <= vars(selector_cls).keys()


def test_each_selector_class_s_search_time_estimator_has_constants_for_exactly_its_series_suite_sizes():
    """Each selector class's `SearchTimeEstimator` holds constants for every suite size of its series, and for no
    other size, so that a change to a series' sizes fails this test, not a run."""
    # --- act / assert -----------------
    for selector_cls in _SELECTOR_CLASSES:
        assert set(selector_cls.search_time_estimator.constants_by_suite_size) == set(selector_cls.series.sizes)


@pytest.mark.parametrize(
    "selector_cls, n_other_candidates, n_published_candidates, largest_suite_size, n_candidates_by_suite_size_expected",
    [
        pytest.param(SunnbearASuiteSelector, 300, 0, 64, {64: 300}, id="smallest_size_only"),
        pytest.param(
            SunnbearBSuiteSelector,
            900,
            100,
            256,
            {256: 744, 128: 256, 64: 128},
            id="b_series_outside_the_a_series_suite",
        ),
        pytest.param(SunnbearASuiteSelector, 900, 100, 256, {256: 1000, 128: 256, 64: 128}, id="3_sizes"),
        pytest.param(PublicationsSuiteSelector, 20, 140, 128, {128: 140, 64: 128}, id="pub_series"),
    ],
)
def test_the_search_candidates_by_suite_size_follow_the_series_candidates_and_the_suite_sizes(
    selector_cls, n_other_candidates, n_published_candidates, largest_suite_size, n_candidates_by_suite_size_expected
):
    """`count_search_candidates_by_suite_size` gives the number of the series' candidates for the search of the
    largest suite, and the size of the next larger suite for the search of each smaller suite that the series
    declares, from the largest suite size down.

    The largest suite of the b-series is searched among the candidates outside the a-series suite of the same size."""
    # --- arrange ----------------------
    pool = _example_pool_with_published_candidates(n_other_candidates, n_published_candidates)

    # --- act / assert -----------------
    n_candidates_by_suite_size = selector_cls.count_search_candidates_by_suite_size(
        pool, largest_suite_size=largest_suite_size
    )
    assert list(n_candidates_by_suite_size.items()) == list(n_candidates_by_suite_size_expected.items())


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
    assert tuple(selector_cls.series for selector_cls in _SELECTOR_CLASSES) == BUILT_IN_SERIES


def test_the_pub_series_selector_selects_without_bins(monkeypatch):
    """A stand-in for max-div's solver selects the first 64 of the 70 candidates of category 1, and the selection
    details of `pub-64` hold no bins."""
    # --- arrange ----------------------
    monkeypatch.setattr(PARALLEL_SOLVER_BUILDER_PATH, FirstItemsSolverBuilder)
    pool = _example_pool_with_published_candidates(10, 70)
    selector = PublicationsSuiteSelector(
        seed=1, iterations_per_worker_by_suite_size=_ITERATIONS_PER_WORKER_BY_SUITE_SIZE
    )

    # --- act --------------------------
    [selection_details] = selector.select_suite_details(pool, largest_suite_size=64)

    # --- assert -----------------------
    suite_test_problems = pool.subset(selection_details.benchmark_suite.problem_ids)
    assert selection_details.separation_info == SuiteSeparationInfo.from_candidate_pool(suite_test_problems)
    assert selection_details.benchmark_suite.name == "pub-64"
    assert selection_details.benchmark_suite.problem_ids == pool.feature_matrix.problem_ids[10:74]
    assert selection_details.edi_bin_info is None
