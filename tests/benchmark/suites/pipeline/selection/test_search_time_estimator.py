"""`SearchTimeEstimator` estimates the time of 1 iteration as its 2 constants applied to the number of candidates, and
the time of a search as that times the iterations per worker."""

import pytest

from sunnbear._core.benchmark.suites.pipeline.selection import SearchTimeEstimator


def test_the_estimated_time_is_linear_in_the_candidates_per_iteration_and_in_the_iterations_per_search():
    """An iteration among 1,000 candidates takes 1e-4 + 1e-7 * 1,000 = 2e-4 s, and a search of 500 iterations per
    worker takes 500 times that."""
    # --- arrange ----------------------
    estimator = SearchTimeEstimator(
        sec_per_iteration_at_zero_candidates=1e-4, sec_per_iteration_per_pool_candidate=1e-7
    )

    # --- act --------------------------
    iteration_sec = estimator.estimate_iteration_sec(1_000)
    search_sec = estimator.estimate_search_sec(1_000, iterations_per_worker=500)

    # --- assert -----------------------
    assert iteration_sec == pytest.approx(2e-4)
    assert search_sec == pytest.approx(0.1)
