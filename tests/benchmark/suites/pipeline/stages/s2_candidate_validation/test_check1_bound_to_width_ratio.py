"""`exceeds_max_valid_interval_bound_to_width_ratio` is true for an interval whose bound-to-width ratio exceeds 100."""

import pytest

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS, max_benchmarkable_bound_to_width_ratio_for
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check1_bound_to_width_ratio import (
    exceeds_max_valid_interval_bound_to_width_ratio,
)
from sunnbear._core.utils.interval_limits import MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO


@pytest.mark.parametrize(
    "a, b, is_ratio_too_large_expected",
    [
        pytest.param(-1.0, 1.0, False, id="ratio_0.5"),
        pytest.param(99.0, 100.0, False, id="ratio_100_at_the_limit"),
        pytest.param(100.0, 101.0, True, id="ratio_101_right_of_0"),
        pytest.param(-101.0, -100.0, True, id="ratio_101_left_of_0"),
    ],
)
def test_the_bound_to_width_ratio_check_rejects_an_interval_whose_ratio_exceeds_100(a, b, is_ratio_too_large_expected):
    """The check rejects a candidate whose ratio ``max(abs(a), abs(b)) / (b - a)`` exceeds 100, on either side of 0;
    one at the limit passes."""
    # --- act / assert -----------------
    assert exceeds_max_valid_interval_bound_to_width_ratio(a, b) is is_ratio_too_large_expected


def test_the_limit_of_validation_is_stricter_than_the_largest_benchmarkable_ratio_at_the_default_n_bisection_fevals():
    """`MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO` lies below the largest bound-to-width ratio that `compute_xtol_range`
    accepts at the default `n_bisection_fevals`."""
    # --- act --------------------------
    max_benchmarkable_ratio = max_benchmarkable_bound_to_width_ratio_for(n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)

    # --- assert -----------------------
    assert max_benchmarkable_ratio > MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO
