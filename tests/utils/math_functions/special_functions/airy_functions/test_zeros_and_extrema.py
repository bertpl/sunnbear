import functools
import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    airy_ai_derivative_zero,
    airy_ai_zero,
    airy_bi_derivative_zero,
    airy_bi_zero,
    scorer_gi_extremum_left_of_maximum,
)

_MPMATH_DIGITS = 40


@pytest.mark.parametrize(
    "zero_finder, mpmath_function, phase_offset",
    [
        # the m-th zero lies close to -(3*pi/8*(4*m - phase_offset))^(2/3)
        pytest.param(airy_ai_zero, mpmath.airyai, 1, id="ai"),
        pytest.param(airy_bi_zero, mpmath.airybi, 3, id="bi"),
        pytest.param(airy_ai_derivative_zero, functools.partial(mpmath.airyai, derivative=1), 3, id="ai-derivative"),
        pytest.param(airy_bi_derivative_zero, functools.partial(mpmath.airybi, derivative=1), 1, id="bi-derivative"),
        pytest.param(scorer_gi_extremum_left_of_maximum, functools.partial(mpmath.diff, mpmath.scorergi), 1, id="gi"),
    ],
)
@pytest.mark.parametrize("m", [1, 2, 3, 4, 5, 10, 33, 1000, 2**20 + 1, 2**31])
def test_zero_lies_within_2_ulps_of_the_exact_one(zero_finder, mpmath_function, phase_offset, m):
    """mpmath's function changes sign between 2 ulps left and 2 ulps right of the result, and the result is the `m`-th
    zero: its distance to the leading term of the zeros' expansion is less than a quarter of the distance between 2
    neighboring zeros."""
    # --- act --------------------------
    x = zero_finder(float(m))

    # --- assert -----------------------
    distance_between_zeros = math.pi / math.sqrt(-x)
    leading_term = -((0.375 * math.pi * (4 * m - phase_offset)) ** (2 / 3))
    assert abs(x - leading_term) < 0.25 * distance_between_zeros
    with mpmath.workdps(_MPMATH_DIGITS):
        two_ulps = 2 * mpmath.mpf(math.ulp(x))
        assert mpmath_function(x - two_ulps) * mpmath_function(x + two_ulps) < 0


@pytest.mark.parametrize(
    "zero_finder",
    [
        airy_ai_zero,
        airy_bi_zero,
        airy_ai_derivative_zero,
        airy_bi_derivative_zero,
        scorer_gi_extremum_left_of_maximum,
    ],
)
def test_zero_below_the_range_of_the_airy_functions_is_nan(zero_finder):
    """The result is NaN where the zero or extremum lies below -1e10."""
    assert math.isnan(zero_finder(1e15))
