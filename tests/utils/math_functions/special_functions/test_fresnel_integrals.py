import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    fresnel_integral_c,
    fresnel_integral_c_difference,
    fresnel_integral_s,
    fresnel_integral_s_difference,
)

# The phase of the ripples at x = 1e15 has about 30 digits before the point, so the values need more than 50 digits.
_MPMATH_DIGITS = 100
_N_RANDOM_ARGUMENTS = 200
# `fresnel_integral_c` and `fresnel_integral_s` call `math.sin` and `math.cos`, whose errors differ between platforms;
# the bound leaves 2 ulps of margin above the documented 5 ulps.
_FRESNEL_INTEGRAL_ULPS = 7.0

_VALUE_FUNCTIONS = [
    pytest.param(fresnel_integral_c, mpmath.fresnelc, id="c"),
    pytest.param(fresnel_integral_s, mpmath.fresnels, id="s"),
]
_DIFFERENCE_FUNCTIONS = [
    pytest.param(fresnel_integral_c_difference, mpmath.fresnelc, id="c"),
    pytest.param(fresnel_integral_s_difference, mpmath.fresnels, id="s"),
]


@pytest.mark.parametrize("fresnel_integral, mpmath_function", _VALUE_FUNCTIONS)
@pytest.mark.parametrize("log2_x_low, log2_x_high", [(-40.0, -1.0), (-1.0, 0.678), (0.679, 5.0), (5.0, 52.0)])
def test_fresnel_integral_agrees_with_mpmath(fresnel_integral, mpmath_function, log2_x_low, log2_x_high):
    """Each Fresnel integral is within `_FRESNEL_INTEGRAL_ULPS` of mpmath's value, on both sides of 1.6 and far into
    the ripples, and is odd."""
    # --- arrange ----------------------
    rng = random.Random(log2_x_low)
    arguments = [2.0 ** rng.uniform(log2_x_low, log2_x_high) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath_function(x)
            value = fresnel_integral(x)
            assert abs(mpmath.mpf(value) - exact) <= _FRESNEL_INTEGRAL_ULPS * math.ulp(float(exact)), x
            assert fresnel_integral(-x) == -value


@pytest.mark.parametrize("fresnel_integral, mpmath_function", _VALUE_FUNCTIONS)
@pytest.mark.parametrize(
    "x, expected",
    [(0.0, 0.0), (1e300, 0.5), (-1e300, -0.5), (math.inf, 0.5), (-math.inf, -0.5), (math.nan, math.nan)],
)
def test_fresnel_integral_at_special_values(fresnel_integral, mpmath_function, x, expected):
    """Each Fresnel integral is 0 at 0, ±1/2 far from it and at ±infinity, and NaN for NaN."""
    assert fresnel_integral(x) == pytest.approx(expected, abs=0.0, nan_ok=True)


# Each range of r leaves out the neighborhood of the extrema of C and S, where the derivative is close to 0 and the
# difference is no longer proportional to u.
@pytest.mark.parametrize("fresnel_integral_difference, mpmath_function", _DIFFERENCE_FUNCTIONS)
@pytest.mark.parametrize(
    "r_low, r_high", [(0.0, 0.0), (1e-9, 0.1), (-0.9, 0.9), (1.05, 1.35), (1.5, 1.65), (20.01, 20.02)]
)
def test_fresnel_integral_difference_keeps_its_relative_accuracy(
    fresnel_integral_difference, mpmath_function, r_low, r_high
):
    """Each difference is within 1e-13 of mpmath's ``F(r + u) - F(r)``, relatively, where the function sums the Taylor
    series, also at the triple zero of ``S`` and where ``u`` is many orders of magnitude below ``r``."""
    # --- arrange ----------------------
    rng = random.Random(r_low)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        r = rng.uniform(r_low, r_high)
        largest_offset = min(0.5, 1.0 / (1.0 + abs(r)))
        arguments.append((rng.choice([-1.0, 1.0]) * largest_offset * 2.0 ** rng.uniform(-50.0, 0.0), r))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for u, r in arguments:
            exact = mpmath_function(mpmath.mpf(r) + mpmath.mpf(u)) - mpmath_function(mpmath.mpf(r))
            value = fresnel_integral_difference(u, r)
            assert abs(mpmath.mpf(value) - exact) <= 1e-13 * abs(exact), (u, r)


@pytest.mark.parametrize(
    "fresnel_integral_difference, fresnel_integral",
    [
        pytest.param(fresnel_integral_c_difference, fresnel_integral_c, id="c"),
        pytest.param(fresnel_integral_s_difference, fresnel_integral_s, id="s"),
    ],
)
@pytest.mark.parametrize(
    "u, r",
    [(0.0, 0.0), (0.0, 1.25), (0.75, 0.25), (-3.0, 1.0), (40.0, 0.5), (1e-300, 1e299), (1.0, 1e300), (-math.inf, 0.5)],
)
def test_fresnel_integral_difference_at_large_and_zero_offsets(fresnel_integral_difference, fresnel_integral, u, r):
    """Each function returns the difference of the 2 values for a large ``|u|``, 0 at ``u = 0``, and a finite value for
    a huge ``r``."""
    assert fresnel_integral_difference(u, r) == pytest.approx(fresnel_integral(r + u) - fresnel_integral(r), abs=1e-15)


@pytest.mark.parametrize("fresnel_integral_difference, mpmath_function", _DIFFERENCE_FUNCTIONS)
@pytest.mark.parametrize("u, r", [(math.nan, 0.5), (0.5, math.nan)])
def test_fresnel_integral_difference_of_nan_is_nan(fresnel_integral_difference, mpmath_function, u, r):
    """Each difference is NaN where ``r`` or ``u`` is NaN."""
    assert math.isnan(fresnel_integral_difference(u, r))
