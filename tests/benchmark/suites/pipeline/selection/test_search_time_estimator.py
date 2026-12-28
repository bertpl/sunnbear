"""`SearchTimeEstimator` estimates a search's time from the `SearchTimeConstants` of its suite size, inverts that
model into iterations per worker, and raises for a suite size without constants. `SearchTimeConstants` rejects
iteration times that do not cover every pool size."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import IterationTime, SearchTimeConstants, SearchTimeEstimator

_SEARCH_TIME_ESTIMATOR = SearchTimeEstimator(
    constants_by_suite_size={
        128: SearchTimeConstants(
            setup_sec=0.5,
            iteration_times=(
                IterationTime(max_n_candidates=300, sec_per_candidate=1e-6),
                IterationTime(sec_per_candidate=3e-6),
            ),
        ),
        64: SearchTimeConstants(setup_sec=0.25, iteration_times=(IterationTime(sec_per_candidate=1e-6),)),
    }
)


@pytest.mark.parametrize(
    "n_candidates, iterations_sec_expected",
    [
        pytest.param(200, 0.1, id="first_range"),
        pytest.param(300, 0.15, id="at_the_bound_of_the_first_range"),
        pytest.param(301, 0.4515, id="last_range"),
    ],
)
def test_a_search_s_estimated_time_is_its_setup_time_plus_the_time_of_its_iterations(
    n_candidates, iterations_sec_expected
):
    """The search that selects the suite of 128 test problems, at 500 iterations per worker, takes its setup time of
    0.5 s plus the time of 500 iterations, for the range that holds its number of candidates."""
    # --- act --------------------------
    search_sec = _SEARCH_TIME_ESTIMATOR.estimate_search_sec(128, n_candidates=n_candidates, iterations_per_worker=500)

    # --- assert -----------------------
    assert search_sec == pytest.approx(0.5 + iterations_sec_expected)


@pytest.mark.parametrize(
    "iteration_times",
    [
        pytest.param((), id="no_value"),
        pytest.param(
            (IterationTime(max_n_candidates=300, sec_per_candidate=1e-6),), id="no_value_for_the_largest_pools"
        ),
        pytest.param(
            (IterationTime(sec_per_candidate=3e-6), IterationTime(max_n_candidates=300, sec_per_candidate=1e-6)),
            id="not_ascending",
        ),
    ],
)
def test_iteration_times_that_do_not_cover_every_pool_size_in_ascending_order_raise(
    iteration_times,
):
    """`SearchTimeConstants` rejects iteration times whose largest pool sizes do not ascend to infinity."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="must ascend to infinity"):
        SearchTimeConstants(
            setup_sec=0.5,
            iteration_times=iteration_times,
        )


@pytest.mark.parametrize(
    "target_sec, iterations_per_worker_expected",
    [
        pytest.param(0.6, 500, id="exact"),
        pytest.param(0.60001, 501, id="rounded_up_to_a_whole_number"),
        pytest.param(0.5 + 2e-4 * 123_456, 124_000, id="rounded_up_to_3_significant_digits"),
        pytest.param(0.5 + 2e-4 * 1_032_582, 1_040_000, id="rounded_up_to_3_significant_digits_above_a_million"),
        pytest.param(0.4, 1, id="shorter_than_the_setup_time"),
        pytest.param(0.0, 1, id="at_least_1"),
    ],
)
def test_the_iterations_per_worker_take_what_remains_of_a_target_time_after_the_setup_time(
    target_sec, iterations_per_worker_expected
):
    """For the search that selects the suite of 128 test problems among 200 candidates, with a setup time of 0.5 s and
    0.2 ms per worker iteration, the iterations per worker take the part of a target time that remains after the setup
    time, rounded up to 3 significant digits, and are at least 1."""
    # --- act --------------------------
    iterations_per_worker = _SEARCH_TIME_ESTIMATOR.compute_iterations_per_worker(
        128, n_candidates=200, target_sec=target_sec
    )

    # --- assert -----------------------
    assert iterations_per_worker == iterations_per_worker_expected


def test_the_iterations_per_worker_per_candidate_make_several_searches_take_a_target_time():
    """The searches of the suites of 128 and 64 test problems run among 256 and 128 candidates.

    - The search of the suite of 128 takes 0.5 s of setup, plus 0.065536 s for each iteration per worker per candidate.
    - The search of the suite of 64 takes 0.25 s of setup, plus 0.016384 s for each iteration per worker per candidate.

    A target of 1.07768 s therefore gives 4 iterations per worker per candidate.
    """
    # --- act --------------------------
    iterations_per_worker_per_candidate = _SEARCH_TIME_ESTIMATOR.compute_iterations_per_worker_per_candidate(
        {128: 256, 64: 128}, target_sec=1.07768
    )

    # --- assert -----------------------
    assert iterations_per_worker_per_candidate == pytest.approx(4.0)


def test_a_suite_size_without_constants_raises():
    """The estimator raises for the search of a suite size that has no measured constants, so that a run never
    guesses a search's time."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="No search time constants were measured for suites of 256 test problems"):
        _SEARCH_TIME_ESTIMATOR.estimate_search_sec(256, n_candidates=512, iterations_per_worker=1)
