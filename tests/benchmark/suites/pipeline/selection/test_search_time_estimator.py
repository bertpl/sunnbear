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
