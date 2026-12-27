import functools
import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    airy_ai,
    airy_ai_and_derivative,
    airy_ai_derivative_difference,
    airy_ai_difference,
    airy_ai_of_sum,
    airy_bi,
    airy_bi_and_derivative,
    airy_bi_derivative_difference,
    airy_bi_difference,
    airy_bi_of_sum,
)

from .random_arguments import random_arguments

_MPMATH_DIGITS = 60
# The difference of an Airy function's values at r + offset and r, with |offset| down to 2^-50, cancels about 15 digits
# of these 2 values, so the differences need more digits.
_MPMATH_DIGITS_FOR_DIFFERENCES = 100
_N_RANDOM_ARGUMENTS = 150
# The functions call `math.exp`, `math.sin` and `math.cos`, whose errors differ between platforms; the bound leaves 6
# ulps of margin above the documented 6 ulps.
_AIRY_ULPS = 12.0

_AI_DERIVATIVE = functools.partial(mpmath.airyai, derivative=1)
_BI_DERIVATIVE = functools.partial(mpmath.airybi, derivative=1)


@pytest.mark.parametrize(
    "function, mpmath_function, x_low, x_high",
    [
        pytest.param(airy_ai_and_derivative, mpmath.airyai, -1e10, -11.5, id="ai-waves"),
        pytest.param(airy_ai_and_derivative, mpmath.airyai, -11.5, 0.0, id="ai-maclaurin-series-below-0"),
        pytest.param(airy_ai_and_derivative, mpmath.airyai, 0.0, 8.0, id="ai-maclaurin-series-above-0"),
        pytest.param(airy_ai_and_derivative, mpmath.airyai, 8.0, 103.0, id="ai-tail"),
        pytest.param(airy_bi_and_derivative, mpmath.airybi, -1e10, -11.5, id="bi-waves"),
        pytest.param(airy_bi_and_derivative, mpmath.airybi, -11.5, 0.0, id="bi-maclaurin-series-below-0"),
        pytest.param(airy_bi_and_derivative, mpmath.airybi, 0.0, 10.5, id="bi-maclaurin-series-above-0"),
        pytest.param(airy_bi_and_derivative, mpmath.airybi, 10.5, 103.9, id="bi-growth"),
    ],
)
def test_airy_function_and_derivative_agree_with_mpmath(function, mpmath_function, x_low, x_high):
    """Each Airy function and its derivative are within `_AIRY_ULPS` of mpmath's values on the x-range of each method
    that computes them."""
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in random_arguments(x_low, x_high, _N_RANDOM_ARGUMENTS):
            for derivative, value in enumerate(function(x)):
                exact = mpmath_function(x, derivative=derivative)
                assert abs(mpmath.mpf(value) - exact) <= _AIRY_ULPS * math.ulp(float(exact)), (x, derivative)


@pytest.mark.parametrize(
    "function, x, expected",
    [
        (airy_ai_and_derivative, -1.1e10, math.nan),
        (airy_ai_and_derivative, -math.inf, math.nan),
        (airy_ai_and_derivative, math.nan, math.nan),
        (airy_ai_and_derivative, 111.0, 0.0),
        (airy_ai_and_derivative, math.inf, 0.0),
        (airy_bi_and_derivative, -1.1e10, math.nan),
        (airy_bi_and_derivative, math.nan, math.nan),
        (airy_bi_and_derivative, 104.9, math.inf),
        (airy_bi_and_derivative, math.inf, math.inf),
    ],
)
def test_airy_function_and_derivative_at_special_values(function, x, expected):
    """Each Airy function and its derivative are NaN below -1e10 and for NaN; those of Ai underflow to 0, and those of
    Bi overflow to infinity."""
    assert function(x) == pytest.approx((expected, expected), abs=0.0, nan_ok=True)


@pytest.mark.parametrize(
    "function, function_and_derivative", [(airy_ai, airy_ai_and_derivative), (airy_bi, airy_bi_and_derivative)]
)
@pytest.mark.parametrize("x", [-20.0, 1.0, 12.0])
def test_airy_function_equals_the_value_beside_its_derivative(function, function_and_derivative, x):
    """`airy_ai` and `airy_bi` return the 1st of the 2 values of the function that also returns the derivative."""
    assert function(x) == function_and_derivative(x)[0]


# The ranges of r leave out the neighborhood of the extrema, where the derivative is close to 0 and the difference is no
# longer proportional to offset.
@pytest.mark.parametrize(
    "function_difference, mpmath_function, r_low, r_high",
    [
        pytest.param(airy_ai_difference, mpmath.airyai, -2.6, -2.0, id="ai-at-a-zero"),
        pytest.param(airy_ai_difference, mpmath.airyai, -0.8, 64.0, id="ai-decay"),
        pytest.param(airy_ai_derivative_difference, _AI_DERIVATIVE, -1.1, -0.9, id="ai-derivative-at-a-zero"),
        pytest.param(airy_ai_derivative_difference, _AI_DERIVATIVE, 0.1, 64.0, id="ai-derivative-tail"),
        pytest.param(airy_bi_difference, mpmath.airybi, -3.5, -3.0, id="bi-at-a-zero"),
        pytest.param(airy_bi_difference, mpmath.airybi, -2.0, 64.0, id="bi-growth"),
        pytest.param(airy_bi_derivative_difference, _BI_DERIVATIVE, -2.4, -2.2, id="bi-derivative-at-a-zero"),
        pytest.param(airy_bi_derivative_difference, _BI_DERIVATIVE, 0.1, 64.0, id="bi-derivative-growth"),
    ],
)
def test_difference_keeps_its_relative_accuracy(function_difference, mpmath_function, r_low, r_high):
    """Where the function sums the Taylor series, its result has a relative error of at most 1e-13 against mpmath, also
    for an ``offset`` many orders of magnitude below ``r``."""
    # --- arrange ----------------------
    rs = random_arguments(r_low, r_high, _N_RANDOM_ARGUMENTS)
    log2_fractions = random_arguments(-50.0, -1.0, _N_RANDOM_ARGUMENTS)
    signs = [(-1.0) ** i for i in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for r, log2_fraction, sign in zip(rs, log2_fractions, signs, strict=True):
            largest_offset = 1.0 / math.sqrt(1.0 + abs(r))
            offset = sign * largest_offset * 2.0**log2_fraction
            exact = mpmath_function(mpmath.mpf(r) + mpmath.mpf(offset)) - mpmath_function(mpmath.mpf(r))
            assert abs(mpmath.mpf(function_difference(r + offset, r, offset)) - exact) <= 1e-13 * abs(exact), (
                offset,
                r,
            )


@pytest.mark.parametrize("r", [2.0**-20, 2.0**-10])
def test_derivative_difference_keeps_its_relative_accuracy_next_to_an_extremum(r):
    """Next to ``x = 0``, where ``Ai'`` and ``Bi'`` have an extremum, the difference of 2 values of each has a relative
    error of at most 1e-13 against mpmath."""
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for function_difference, mpmath_function in (
            (airy_ai_derivative_difference, _AI_DERIVATIVE),
            (airy_bi_derivative_difference, _BI_DERIVATIVE),
        ):
            for offset in (-r, -0.5 * r, 2.0**-40 * r, r):
                exact = mpmath_function(mpmath.mpf(r) + mpmath.mpf(offset)) - mpmath_function(mpmath.mpf(r))
                assert abs(mpmath.mpf(function_difference(r + offset, r, offset)) - exact) <= 1e-13 * abs(exact), offset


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
    "function_and_derivative, function_difference, derivative_difference, function_of_sum",
    [
        pytest.param(
            airy_ai_and_derivative, airy_ai_difference, airy_ai_derivative_difference, airy_ai_of_sum, id="ai"
        ),
        pytest.param(
            airy_bi_and_derivative, airy_bi_difference, airy_bi_derivative_difference, airy_bi_of_sum, id="bi"
        ),
    ],
)
@pytest.mark.parametrize("offset, r", [(0.0, 1.0), (0.25, 1.0), (3.0, -5.0), (20.0, 4.0), (-3.0, 2.0), (-40.0, 20.0)])
def test_differences_and_function_of_sum_agree_with_the_values(
    function_and_derivative, function_difference, derivative_difference, function_of_sum, offset, r
):
    """``F(r + offset) - F(r)``, ``F'(r + offset) - F'(r)`` and ``F(r + offset)`` agree with the values of ``F`` and
    ``F'``, inside and outside the Taylor series' range."""
    # --- arrange ----------------------
    value_at_r, derivative_at_r = function_and_derivative(r)
    value, derivative = function_and_derivative(r + offset)

    # --- act / assert -----------------
    assert function_difference(r + offset, r, offset) == pytest.approx(value - value_at_r, rel=1e-13, abs=1e-15)
    assert derivative_difference(r + offset, r, offset) == pytest.approx(
        derivative - derivative_at_r, rel=1e-13, abs=1e-15
    )
    assert function_of_sum(offset, r) == pytest.approx(value, rel=1e-13, abs=0.0)


_NAN_OFFSETS_AND_RS = [(math.nan, 1.0), (0.5, math.nan), (-1.1e10, 1.0), (1e-6, -1.1e10)]


@pytest.mark.parametrize(
    "function_difference",
    [airy_ai_difference, airy_ai_derivative_difference, airy_bi_difference, airy_bi_derivative_difference],
)
@pytest.mark.parametrize("offset, r", _NAN_OFFSETS_AND_RS)
def test_difference_is_nan_for_nan_and_left_of_its_range(function_difference, offset, r):
    """Each difference is NaN where ``r`` or ``offset`` is NaN, and where ``r`` or ``r + offset`` lies below -1e10."""
    assert math.isnan(function_difference(r + offset, r, offset))


@pytest.mark.parametrize("function_of_sum", [airy_ai_of_sum, airy_bi_of_sum])
@pytest.mark.parametrize("offset, r", _NAN_OFFSETS_AND_RS)
def test_function_of_sum_is_nan_for_nan_and_left_of_its_range(function_of_sum, offset, r):
    """Each function of a sum is NaN where ``r`` or ``offset`` is NaN, and where ``r`` or ``r + offset`` lies below
    -1e10."""
    assert math.isnan(function_of_sum(offset, r))
