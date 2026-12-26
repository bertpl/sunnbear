import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    airy_ai,
    airy_ai_difference,
    airy_ai_of_sum,
    airy_bi,
    airy_bi_difference,
    airy_bi_of_sum,
)

_MPMATH_DIGITS = 60
# The difference of an Airy function's values at r + offset and r, with |offset| down to 2^-50, cancels about 15 digits
# of these 2 values, so the differences need more digits.
_MPMATH_DIGITS_FOR_DIFFERENCES = 100
_N_RANDOM_ARGUMENTS = 150
# `airy_ai` and `airy_bi` call `math.exp`, whose errors differ between platforms; the bound leaves 3 ulps of margin
# above the documented 9 ulps.
_AIRY_ULPS = 12.0


@pytest.mark.parametrize(
    "function, mpmath_function, x_low, x_high",
    [
        pytest.param(airy_ai, mpmath.airyai, -11.5, 0.0, id="ai-maclaurin-series-below-0"),
        pytest.param(airy_ai, mpmath.airyai, 0.0, 8.0, id="ai-maclaurin-series-above-0"),
        pytest.param(airy_ai, mpmath.airyai, 8.0, 103.0, id="ai-continued-fraction"),
        pytest.param(airy_bi, mpmath.airybi, -11.5, 0.0, id="bi-maclaurin-series-below-0"),
        pytest.param(airy_bi, mpmath.airybi, 0.0, 10.5, id="bi-maclaurin-series-above-0"),
        pytest.param(airy_bi, mpmath.airybi, 10.5, 104.0, id="bi-asymptotic-series"),
    ],
)
def test_airy_function_agrees_with_mpmath(function, mpmath_function, x_low, x_high):
    """Each Airy function is within `_AIRY_ULPS` of mpmath's value on the x-range of each method that computes it."""
    # --- arrange ----------------------
    rng = random.Random(x_low)
    arguments = [rng.uniform(x_low, x_high) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath_function(x)
            assert abs(mpmath.mpf(function(x)) - exact) <= _AIRY_ULPS * math.ulp(float(exact)), x


@pytest.mark.parametrize(
    "function, x, expected",
    [
        (airy_ai, -11.6, math.nan),
        (airy_ai, -math.inf, math.nan),
        (airy_ai, math.nan, math.nan),
        (airy_ai, 111.0, 0.0),
        (airy_ai, math.inf, 0.0),
        (airy_bi, -11.6, math.nan),
        (airy_bi, math.nan, math.nan),
        (airy_bi, 104.9, math.inf),
        (airy_bi, math.inf, math.inf),
    ],
)
def test_airy_function_at_special_values(function, x, expected):
    """Each Airy function is NaN below -11.5 and for NaN; Ai underflows to 0, and Bi overflows to infinity."""
    assert function(x) == pytest.approx(expected, abs=0.0, nan_ok=True)


# The ranges of r leave out the neighborhood of the extrema, where the derivative is close to 0 and the difference is no
# longer proportional to offset.
@pytest.mark.parametrize(
    "function_difference, mpmath_function, r_low, r_high",
    [
        pytest.param(airy_ai_difference, mpmath.airyai, -2.6, -2.0, id="ai-at-a-zero"),
        pytest.param(airy_ai_difference, mpmath.airyai, -0.8, 8.0, id="ai-decay"),
        pytest.param(airy_bi_difference, mpmath.airybi, -3.5, -3.0, id="bi-at-a-zero"),
        pytest.param(airy_bi_difference, mpmath.airybi, -2.0, 8.0, id="bi-growth"),
    ],
)
def test_difference_keeps_its_relative_accuracy(function_difference, mpmath_function, r_low, r_high):
    """Where the function sums the Taylor series, its result has a relative error of at most 1e-13 against mpmath, also
    for an ``offset`` many orders of magnitude below ``r``."""
    # --- arrange ----------------------
    rng = random.Random(r_low)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        r = rng.uniform(r_low, r_high)
        largest_offset = 1.0 / math.sqrt(1.0 + abs(r))
        arguments.append((rng.choice([-1.0, 1.0]) * largest_offset * 2.0 ** rng.uniform(-50.0, -1.0), r))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for offset, r in arguments:
            exact = mpmath_function(mpmath.mpf(r) + mpmath.mpf(offset)) - mpmath_function(mpmath.mpf(r))
            assert abs(mpmath.mpf(function_difference(offset, r)) - exact) <= 1e-13 * abs(exact), (offset, r)


@pytest.mark.parametrize(
    "function_of_sum, mpmath_function, mpmath_zero",
    [
        pytest.param(airy_ai_of_sum, mpmath.airyai, mpmath.airyaizero, id="ai"),
        pytest.param(airy_bi_of_sum, mpmath.airybi, mpmath.airybizero, id="bi"),
    ],
)
@pytest.mark.parametrize("m", [1, 3, 6])
def test_function_of_sum_keeps_its_relative_accuracy_next_to_a_zero(function_of_sum, mpmath_function, mpmath_zero, m):
    """With ``r`` the float64 nearest to a zero, ``F(r + offset)`` is within 1e-11 of mpmath's, relatively, for
    ``|offset|`` from 2^-44 to 1."""
    # --- arrange ----------------------
    r = float(mpmath_zero(m))
    offsets = [sign * 2.0**-k for k in range(45) for sign in (-1.0, 1.0)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for offset in offsets:
            exact = mpmath_function(mpmath.mpf(r) + mpmath.mpf(offset))
            assert abs(mpmath.mpf(function_of_sum(offset, r)) - exact) <= 1e-11 * abs(exact), offset


@pytest.mark.parametrize(
    "function_difference, function_of_sum, function",
    [
        pytest.param(airy_ai_difference, airy_ai_of_sum, airy_ai, id="ai"),
        pytest.param(airy_bi_difference, airy_bi_of_sum, airy_bi, id="bi"),
    ],
)
@pytest.mark.parametrize("offset, r", [(0.0, 1.0), (0.25, 1.0), (3.0, -5.0), (20.0, 4.0), (-3.0, 2.0)])
def test_difference_and_function_of_sum_agree_with_the_values(
    function_difference, function_of_sum, function, offset, r
):
    """``F(r + offset) - F(r)`` and ``F(r + offset)`` agree with the values of ``F``, inside and outside the Taylor
    series' range."""
    assert function_difference(offset, r) == pytest.approx(function(r + offset) - function(r), rel=1e-13, abs=1e-15)
    assert function_of_sum(offset, r) == pytest.approx(function(r + offset), rel=1e-13, abs=0.0)


@pytest.mark.parametrize("function", [airy_ai_difference, airy_bi_difference, airy_ai_of_sum, airy_bi_of_sum])
@pytest.mark.parametrize("offset, r", [(math.nan, 1.0), (0.5, math.nan), (-1.0, -11.0), (-0.2, -11.4)])
def test_difference_and_function_of_sum_are_nan_for_nan_and_left_of_their_range(function, offset, r):
    """Each function is NaN where ``r`` or ``offset`` is NaN, and where ``r + offset`` lies below -11.5."""
    assert math.isnan(function(offset, r))


@pytest.mark.parametrize("function_difference", [airy_ai_difference, airy_bi_difference])
@pytest.mark.parametrize("r", [-11.6, 8.1])
def test_difference_is_nan_for_r_outside_its_range(function_difference, r):
    """Each difference is NaN for ``r`` below -11.5 or above 8."""
    assert math.isnan(function_difference(1.0, r))
