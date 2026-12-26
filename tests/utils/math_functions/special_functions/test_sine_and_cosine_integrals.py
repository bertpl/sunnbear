import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import cosine_integral, sine_integral_minus_half_pi
from sunnbear._core.utils.math_functions.special_functions.sine_and_cosine_integral_taylor_segments import (
    CI_TAYLOR_SEGMENTS,
    SI_MINUS_HALF_PI_TAYLOR_SEGMENTS,
)

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 300
# The functions call `math.sin`, `math.cos` and `math.log`, whose errors differ between platforms; the bound leaves
# a margin above the one that the functions' docstrings give.
_SINE_AND_COSINE_INTEGRAL_ULPS = 8.0
# Next to a zero beyond the 6th, the last one that a Taylor segment covers, the test bounds the absolute error, by
# `_ABSOLUTE_ERROR_BOUND_TIMES_X` divided by x. It allows that error above `_ABSOLUTE_ERROR_BOUND_MIN_X`, which lies
# just above the 6th zero of Ci but below that of Si - pi/2. The test next to the first 6 zeros covers that zero of
# Si - pi/2.
_ABSOLUTE_ERROR_BOUND_MIN_X = 16.0
_ABSOLUTE_ERROR_BOUND_TIMES_X = 1e-15


def _mpmath_sine_integral_minus_half_pi(x: float) -> mpmath.mpf:
    """Return ``Si(x) - pi/2`` at mpmath's current precision."""
    return mpmath.si(x) - mpmath.pi / 2


_FUNCTIONS = {
    "Si - pi/2": (sine_integral_minus_half_pi, _mpmath_sine_integral_minus_half_pi, SI_MINUS_HALF_PI_TAYLOR_SEGMENTS),
    "Ci": (cosine_integral, mpmath.ci, CI_TAYLOR_SEGMENTS),
}


@pytest.mark.parametrize(
    "function_name, x_low, x_high",
    [
        ("Si - pi/2", -1e10, -4.0),
        ("Si - pi/2", -4.0, -1.0),
        ("Si - pi/2", -1.0, 1.0),
        ("Si - pi/2", 1.0, 4.0),
        ("Si - pi/2", 4.0, 18.0),
        ("Si - pi/2", 18.0, 1e3),
        ("Si - pi/2", 1e3, 1e10),
        ("Ci", 2.0**-1000, 1e-3),
        ("Ci", 1e-3, 0.4865),
        ("Ci", 0.4865, 4.0),
        ("Ci", 4.0, 16.0),
        ("Ci", 16.0, 1e3),
        ("Ci", 1e3, 1e10),
    ],
)
def test_sine_and_cosine_integrals_agree_with_mpmath(function_name, x_low, x_high):
    """Each function is within `_SINE_AND_COSINE_INTEGRAL_ULPS` of mpmath's value over each range, except next to a zero
    beyond the 6th, where its absolute error is at most `_ABSOLUTE_ERROR_BOUND_TIMES_X` divided by x."""
    # --- arrange ----------------------
    function, mpmath_function, _ = _FUNCTIONS[function_name]
    rng = random.Random(f"{function_name} from {x_low}")
    if x_low > 0.0:
        arguments = [math.exp(rng.uniform(math.log(x_low), math.log(x_high))) for _ in range(_N_RANDOM_ARGUMENTS)]
    else:
        arguments = [rng.uniform(x_low, x_high) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath_function(x)
            tolerance = _SINE_AND_COSINE_INTEGRAL_ULPS * math.ulp(float(exact))
            if x > _ABSOLUTE_ERROR_BOUND_MIN_X:
                tolerance = max(tolerance, _ABSOLUTE_ERROR_BOUND_TIMES_X / x)
            assert abs(mpmath.mpf(function(x)) - exact) <= tolerance, x


@pytest.mark.parametrize("function_name", list(_FUNCTIONS))
def test_sine_and_cosine_integrals_keep_their_relative_accuracy_next_to_their_first_6_zeros(function_name):
    """Each function is within `_SINE_AND_COSINE_INTEGRAL_ULPS` of mpmath's value down to a relative distance of 2^-52
    from each of its first 6 zeros."""
    # --- arrange ----------------------
    function, mpmath_function, segments = _FUNCTIONS[function_name]
    zeros = [segment.center.hi for segment in segments if segment.coefficients[0] == 0.0]
    rng = random.Random(function_name)
    arguments = [
        zero * (1.0 + rng.choice([-1.0, 1.0]) * rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(4, 52))
        for zero in zeros
        for _ in range(100)
    ]

    # --- act / assert -----------------
    assert len(zeros) == 6
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath_function(x)
            assert abs(mpmath.mpf(function(x)) - exact) <= _SINE_AND_COSINE_INTEGRAL_ULPS * math.ulp(float(exact)), x


@pytest.mark.parametrize(
    "function, x, expected",
    [
        (sine_integral_minus_half_pi, 0.0, -0.5 * math.pi),
        (sine_integral_minus_half_pi, math.inf, 0.0),
        (sine_integral_minus_half_pi, -math.inf, -math.pi),
        (sine_integral_minus_half_pi, math.nan, math.nan),
        (cosine_integral, 0.0, -math.inf),
        (cosine_integral, math.inf, 0.0),
        (cosine_integral, -1.0, math.nan),
        (cosine_integral, math.nan, math.nan),
    ],
)
def test_sine_and_cosine_integrals_at_special_values(function, x, expected):
    """Each function gives its limits at infinity, NaN for NaN, and its value at 0; ``Ci`` is NaN below 0."""
    assert function(x) == pytest.approx(expected, abs=0.0, nan_ok=True)


@pytest.mark.parametrize(
    "segments, mpmath_function, mpmath_numerator, zero_guesses",
    [
        pytest.param(
            SI_MINUS_HALF_PI_TAYLOR_SEGMENTS,
            _mpmath_sine_integral_minus_half_pi,
            mpmath.sin,
            [1.926] + [(k + 0.5) * math.pi for k in range(1, 6)],
            id="Si - pi/2",
        ),
        pytest.param(CI_TAYLOR_SEGMENTS, mpmath.ci, mpmath.cos, [0.6165] + [k * math.pi for k in range(1, 6)], id="Ci"),
    ],
)
def test_taylor_segments_hold_the_mpmath_values(segments, mpmath_function, mpmath_numerator, zero_guesses):
    """Each segment's coefficients are the float64 values of mpmath's, and the segments with ``a_0 = 0`` are centered on
    the first 6 zeros.

    The derivative of each function is `mpmath_numerator`, a sine or a cosine, divided by x.
    """
    with mpmath.workdps(80):
        # --- arrange ------------------
        expected_zeros = [mpmath.findroot(mpmath_function, guess) for guess in zero_guesses]
        expected_coefficients = []
        for segment in segments:
            center = mpmath.mpf(segment.center.hi) + mpmath.mpf(segment.center.lo)
            n = len(segment.coefficients)
            derivative = [*mpmath.taylor(lambda x: mpmath_numerator(x) / x, center, n - 2)]
            if segment.coefficients[0] == 0.0:
                value_at_center = 0.0
            else:
                value_at_center = float(mpmath_function(center))
            expected_coefficients.append([value_at_center, *(float(b / (k + 1)) for k, b in enumerate(derivative))])

        # --- assert -------------------
        zeros = [segment.center for segment in segments if segment.coefficients[0] == 0.0]
        assert zeros == [(float(zero), float(zero - float(zero))) for zero in expected_zeros]
        for segment, expected in zip(segments, expected_coefficients, strict=True):
            assert segment.coefficients.tolist() == pytest.approx(expected, rel=2e-16, abs=0.0)
