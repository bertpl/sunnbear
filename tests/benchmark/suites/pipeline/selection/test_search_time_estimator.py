"""`SearchTimeEstimator` estimates the time of a search among N candidates, at I iterations per worker, as
`fixed_sec_per_search + I * (sec_per_iteration_at_zero_candidates + sec_per_iteration_per_pool_candidate * N)`."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import SearchTimeEstimator

_SEARCH_TIME_ESTIMATOR = SearchTimeEstimator(
    fixed_sec_per_search=0.5, sec_per_iteration_at_zero_candidates=1e-4, sec_per_iteration_per_pool_candidate=1e-7
)


def test_an_iteration_s_estimated_time_grows_linearly_with_the_number_of_candidates():
    """An iteration's estimated time is the constant part plus the growth per candidate times the candidates."""
    # --- act --------------------------
    iteration_sec = _SEARCH_TIME_ESTIMATOR.estimate_iteration_sec(1_000)

    # --- assert -----------------------
    assert iteration_sec == pytest.approx(1e-4 + 1e-7 * 1_000)


def test_a_search_s_estimated_time_is_its_fixed_time_plus_the_time_of_its_iterations():
    """A search of 500 iterations per worker among 1,000 candidates takes the fixed time per search of 0.5 s plus 500
    times the 0.2 ms of 1 iteration."""
    # --- act --------------------------
    search_sec = _SEARCH_TIME_ESTIMATOR.estimate_search_sec(1_000, iterations_per_worker=500)

    # --- assert -----------------------
    assert search_sec == pytest.approx(0.5 + 0.1)


@pytest.mark.parametrize(
    "target_sec, iterations_per_worker_expected",
    [
        pytest.param(0.6, 500, id="exact"),
        pytest.param(0.60009, 500, id="rounded_down"),
        pytest.param(0.60011, 501, id="rounded_up"),
        pytest.param(0.4, 1, id="shorter_than_the_fixed_time"),
        pytest.param(0.0, 1, id="at_least_1"),
    ],
)
def test_the_iterations_per_worker_take_what_remains_of_a_target_time_after_the_fixed_time(
    target_sec, iterations_per_worker_expected
):
    """At a fixed time per search of 0.5 s and 0.2 ms per iteration among 1,000 candidates, the iterations per worker
    take the part of a target time that remains after the fixed time, rounded to the nearest whole number, and are at
    least 1."""
    # --- act --------------------------
    iterations_per_worker = _SEARCH_TIME_ESTIMATOR.compute_iterations_per_worker(1_000, target_sec=target_sec)

    # --- assert -----------------------
    assert iterations_per_worker == iterations_per_worker_expected


def test_the_iterations_per_worker_per_candidate_make_several_searches_take_a_target_time():
    """Searches among 1,000 and 500 candidates take 2 fixed times per search of 0.5 s, plus 0.2 s and 0.075 s per
    iteration per worker per candidate, so a target of 2.1 s gives 4 iterations per worker per candidate."""
    # --- act --------------------------
    iterations_per_worker_per_candidate = _SEARCH_TIME_ESTIMATOR.compute_iterations_per_worker_per_candidate(
        [1_000, 500], target_sec=2.1
    )

    # --- assert -----------------------
    assert iterations_per_worker_per_candidate == pytest.approx(4.0)
