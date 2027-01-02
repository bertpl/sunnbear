import math

import pytest

from sunnbear._core.problems.core.values_at_bounds import has_large_enough_abs_values_at_bounds


@pytest.mark.parametrize(
    "value_at_a, value_at_b, expected",
    [
        pytest.param(-1.0, 2.0, True, id="large"),
        pytest.param(-(2.0**-1000), 2.0**-1000, True, id="both_at_the_limit"),
        pytest.param(-(2.0**-1001), 1.0, False, id="small_at_a"),
        pytest.param(-1.0, 2.0**-1001, False, id="small_at_b"),
        pytest.param(0.0, 1.0, False, id="zero"),
        pytest.param(math.nan, 1.0, False, id="nan_at_a"),
        pytest.param(-1.0, math.nan, False, id="nan_at_b"),
    ],
)
def test_has_large_enough_abs_values_at_bounds(value_at_a, value_at_b, expected):
    """The result is True exactly if ``abs(f)`` is at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS` at both bounds, at
    ``c = 0``."""
    # --- arrange ----------------------
    value_by_x_and_c = {(-3.0, 0.0): value_at_a, (4.0, 0.0): value_at_b}

    # --- act / assert -----------------
    assert has_large_enough_abs_values_at_bounds(lambda x, c: value_by_x_and_c[x, c], -3.0, 4.0) is expected
