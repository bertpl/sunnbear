import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    scorer_gi_and_derivative,
    scorer_gi_difference,
    scorer_hi_and_derivative,
    scorer_hi_difference,
)

from .random_arguments import random_arguments

_MPMATH_DIGITS = 60
# The difference of 2 values cancels up to about 27 digits: 21 for the smallest offset, and 6 more next to the maximum
# of Gi, where the function is nearly flat.
_MPMATH_DIGITS_FOR_DIFFERENCES = 100
_N_RANDOM_ARGUMENTS = 100
_X_OF_MAXIMUM_OF_GI = 0.609075417073051


@pytest.mark.parametrize(
    "function, mpmath_function, x_low, x_high, value_ulps, derivative_ulps",
    [
        # next to a zero of Gi or Gi', the error in ulps is larger, because the error stays proportional to the height
        # of the waves while the value approaches 0
        pytest.param(scorer_gi_and_derivative, mpmath.scorergi, -1e6, -14.5, 40, 40, id="gi-waves"),
        pytest.param(scorer_gi_and_derivative, mpmath.scorergi, -14.5, 8.0, 8, 8, id="gi-maclaurin-series"),
        # toward 14.5, the terms of the Maclaurin series cancel more and more
        pytest.param(scorer_gi_and_derivative, mpmath.scorergi, 8.0, 14.5, 40, 2500, id="gi-end-of-maclaurin-series"),
        # the smallest term of the asymptotic series, which limits its accuracy, is largest next to 14.5
        pytest.param(scorer_gi_and_derivative, mpmath.scorergi, 14.5, 20.0, 16, 300, id="gi-start-of-tail"),
        pytest.param(scorer_gi_and_derivative, mpmath.scorergi, 20.0, 1e12, 12, 12, id="gi-tail"),
        pytest.param(scorer_hi_and_derivative, mpmath.scorerhi, -1e12, -20.0, 12, 12, id="hi-tail"),
        pytest.param(scorer_hi_and_derivative, mpmath.scorerhi, -20.0, -14.5, 12, 120, id="hi-start-of-tail"),
        pytest.param(scorer_hi_and_derivative, mpmath.scorerhi, -14.5, -8.0, 8, 500, id="hi-end-of-maclaurin-series"),
        pytest.param(scorer_hi_and_derivative, mpmath.scorerhi, -8.0, 14.5, 8, 8, id="hi-maclaurin-series"),
        pytest.param(scorer_hi_and_derivative, mpmath.scorerhi, 14.5, 103.9, 12, 12, id="hi-growth"),
    ],
)
def test_scorer_function_and_derivative_agree_with_mpmath(
    function, mpmath_function, x_low, x_high, value_ulps, derivative_ulps
):
    """Each Scorer function and its derivative agree with mpmath's values on the x-range of each method that computes
    them."""
    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in random_arguments(x_low, x_high, _N_RANDOM_ARGUMENTS):
            value, derivative = function(x)
            exact_value, exact_derivative = mpmath_function(x), mpmath.diff(mpmath_function, x)
            assert abs(mpmath.mpf(value) - exact_value) <= value_ulps * math.ulp(float(exact_value)), x
            assert abs(mpmath.mpf(derivative) - exact_derivative) <= derivative_ulps * math.ulp(
                float(exact_derivative)
            ), x


@pytest.mark.parametrize(
    "function, x, expected",
    [
        (scorer_gi_and_derivative, -1.1e10, (math.nan, math.nan)),
        (scorer_gi_and_derivative, math.nan, (math.nan, math.nan)),
        (scorer_gi_and_derivative, math.inf, (0.0, 0.0)),
        (scorer_hi_and_derivative, -math.inf, (0.0, 0.0)),
        (scorer_hi_and_derivative, math.nan, (math.nan, math.nan)),
        (scorer_hi_and_derivative, 105.0, (math.inf, math.inf)),
        (scorer_hi_and_derivative, math.inf, (math.inf, math.inf)),
    ],
)
def test_scorer_function_and_derivative_at_special_values(function, x, expected):
    """Each Scorer function and its derivative are NaN for NaN, and those of Gi also below -1e10; both functions
    approach 0 on their tail, and Hi overflows to infinity."""
    assert function(x) == pytest.approx(expected, abs=0.0, nan_ok=True)


@pytest.mark.parametrize(
    "function_difference, mpmath_function, r_low, r_high",
    [
        pytest.param(
            scorer_gi_difference,
            mpmath.scorergi,
            _X_OF_MAXIMUM_OF_GI + 2.0**-20,
            _X_OF_MAXIMUM_OF_GI + 2.0**-19,
            id="gi-next-to-its-maximum",
        ),
        pytest.param(scorer_gi_difference, mpmath.scorergi, 0.8, 14.5, id="gi-taylor-series"),
        pytest.param(scorer_gi_difference, mpmath.scorergi, 14.5, 1e9, id="gi-tail"),
        pytest.param(scorer_hi_difference, mpmath.scorerhi, -1e9, -14.5, id="hi-tail"),
        pytest.param(scorer_hi_difference, mpmath.scorerhi, -14.5, 60.0, id="hi-taylor-series"),
    ],
)
def test_difference_keeps_its_relative_accuracy(function_difference, mpmath_function, r_low, r_high):
    """The difference has a relative error of at most 1e-12 against mpmath, for an ``offset`` from 2^-70 times ``r`` to
    a 10th of ``r``."""
    # --- arrange ----------------------
    rs = random_arguments(r_low, r_high, _N_RANDOM_ARGUMENTS)
    log2_fractions = random_arguments(-70.0, math.log2(0.1), _N_RANDOM_ARGUMENTS)
    signs = [(-1.0) ** i for i in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for r, log2_fraction, sign in zip(rs, log2_fractions, signs, strict=True):
            offset = sign * abs(r) * 2.0**log2_fraction
            exact = mpmath_function(mpmath.mpf(r) + mpmath.mpf(offset)) - mpmath_function(mpmath.mpf(r))
            assert abs(mpmath.mpf(function_difference(r + offset, offset, r)) - exact) <= 1e-12 * abs(exact), (
                offset,
                r,
            )


@pytest.mark.parametrize(
    "function_and_derivative, function_difference, offset, r",
    [
        pytest.param(scorer_gi_and_derivative, scorer_gi_difference, 5.0, 2.0, id="gi-outside-the-taylor-series"),
        pytest.param(scorer_gi_and_derivative, scorer_gi_difference, 0.1, -20.0, id="gi-on-the-waves"),
        pytest.param(scorer_gi_and_derivative, scorer_gi_difference, 50.0, 20.0, id="gi-far-along-the-tail"),
        pytest.param(scorer_hi_and_derivative, scorer_hi_difference, 5.0, -2.0, id="hi-outside-the-taylor-series"),
        pytest.param(scorer_hi_and_derivative, scorer_hi_difference, -50.0, -20.0, id="hi-far-along-the-tail"),
    ],
)
def test_difference_agrees_with_the_values(function_and_derivative, function_difference, offset, r):
    """The difference agrees with that of the values where the 2 values lie far apart, and also on the waves of Gi."""
    # --- arrange ----------------------
    expected = function_and_derivative(r + offset)[0] - function_and_derivative(r)[0]

    # --- act / assert -----------------
    assert function_difference(r + offset, offset, r) == pytest.approx(expected, rel=1e-13, abs=0.0)


@pytest.mark.parametrize("function_difference", [scorer_gi_difference, scorer_hi_difference])
@pytest.mark.parametrize("offset, r", [(math.nan, 1.0), (0.5, math.nan)])
def test_difference_is_nan_for_nan(function_difference, offset, r):
    """Each difference is NaN where ``r`` or ``offset`` is NaN."""
    assert math.isnan(function_difference(r + offset, offset, r))
