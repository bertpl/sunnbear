"""`SearchTimeEstimator` estimates the time of 1 iteration among N candidates as
`sec_per_iteration_at_zero_candidates + sec_per_iteration_per_pool_candidate * N`."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import SearchTimeEstimator


def test_an_iteration_s_estimated_time_grows_linearly_with_the_number_of_candidates():
    """An iteration's estimated time is the constant part plus the growth per candidate times the candidates."""
    # --- arrange ----------------------
    estimator = SearchTimeEstimator(
        sec_per_iteration_at_zero_candidates=1e-4, sec_per_iteration_per_pool_candidate=1e-7
    )

    # --- act --------------------------
    iteration_sec = estimator.estimate_iteration_sec(1_000)

    # --- assert -----------------------
    assert iteration_sec == pytest.approx(1e-4 + 1e-7 * 1_000)


def test_a_search_s_estimated_time_is_its_iterations_per_worker_times_an_iteration_s_time():
    """A search of 500 iterations per worker among 1,000 candidates takes 500 times the time of 1 iteration."""
    # --- arrange ----------------------
    estimator = SearchTimeEstimator(
        sec_per_iteration_at_zero_candidates=1e-4, sec_per_iteration_per_pool_candidate=1e-7
    )

    # --- act --------------------------
    search_sec = estimator.estimate_search_sec(1_000, iterations_per_worker=500)

    # --- assert -----------------------
    assert search_sec == pytest.approx(500 * 2e-4)


@pytest.mark.parametrize(
    "target_sec, iterations_per_worker_expected",
    [
        pytest.param(0.1, 500, id="exact"),
        pytest.param(0.10009, 500, id="rounded_down"),
        pytest.param(0.10011, 501, id="rounded_up"),
        pytest.param(0.0, 1, id="at_least_1"),
    ],
)
def test_the_iterations_per_worker_of_a_target_time_are_rounded_to_the_nearest_and_at_least_1(
    target_sec, iterations_per_worker_expected
):
    """At 0.2 ms per iteration among 1,000 candidates, a target of 0.1 s gives 500 iterations per worker, targets of
    500.45 and 500.55 iterations give 500 and 501, and a target of 0 gives 1."""
    # --- arrange ----------------------
    estimator = SearchTimeEstimator(
        sec_per_iteration_at_zero_candidates=1e-4, sec_per_iteration_per_pool_candidate=1e-7
    )

    # --- act --------------------------
    iterations_per_worker = estimator.compute_iterations_per_worker(1_000, target_sec=target_sec)

    # --- assert -----------------------
    assert iterations_per_worker == iterations_per_worker_expected
