import math
import random
from fractions import Fraction

import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble, dd_exp, dd_log, dd_sin_pi, dd_sqrt

from .helpers import MPMATH_DIGITS, error_in_106_bit_ulps, random_double_double, to_mpmath

_N_RANDOM_ARGUMENTS = 1000


def _random_double_double_near(rng: random.Random, center: Fraction, *, closest_distance_bits: int) -> DoubleDouble:
    """Return the double-double nearest to `center` plus a random distance from 2^-closest_distance_bits to 1/2."""
    distance = Fraction(rng.uniform(-1.0, 1.0)) * Fraction(2) ** -rng.randint(1, closest_distance_bits)
    return DoubleDouble.from_fraction(center + distance)


def _random_positive_double_double(
    rng: random.Random, *, smallest_exponent: int, largest_exponent: int
) -> DoubleDouble:
    """Return a random positive double-double whose ``hi`` has an exponent in the given range."""
    x = random_double_double(rng, smallest_exponent=smallest_exponent, largest_exponent=largest_exponent)
    if x.hi < 0.0:
        return DoubleDouble(-x.hi, -x.lo)
    else:
        return x


# Each entry draws random arguments from 1 range of a function, where the function keeps a relative error of a few times
# 2^-106; the ranges stay above about 2^-969, where values lose digits in their lo parts.
_RANDOM_ARGUMENT_DRAWS = {
    "sqrt over the whole range": lambda rng: _random_positive_double_double(
        rng, smallest_exponent=-960, largest_exponent=1000
    ),
    "exp over its normal range": lambda rng: DoubleDouble.from_fraction(
        Fraction(rng.uniform(-670.0, 709.78)) + Fraction(rng.uniform(-1.0, 1.0)) * Fraction(2) ** -60
    ),
    "exp next to 0": lambda rng: random_double_double(rng, smallest_exponent=-60, largest_exponent=-1),
    "log over the whole range": lambda rng: _random_positive_double_double(
        rng, smallest_exponent=-1000, largest_exponent=1000
    ),
    "log next to 1": lambda rng: _random_double_double_near(rng, Fraction(1), closest_distance_bits=100),
    "sin_pi up to 2^40": lambda rng: random_double_double(rng, smallest_exponent=-20, largest_exponent=40),
    "sin_pi next to integers": lambda rng: _random_double_double_near(
        rng, Fraction(rng.randint(-1000, 1000)), closest_distance_bits=60
    ),
    "sin_pi next to half-integers": lambda rng: _random_double_double_near(
        rng, Fraction(1, 2) + rng.randint(-1000, 1000), closest_distance_bits=60
    ),
}


@pytest.mark.parametrize(
    "function, mpmath_function, draw_name, largest_106_bit_ulps",
    [
        (dd_sqrt, mpmath.sqrt, "sqrt over the whole range", 3.0),
        (dd_exp, mpmath.exp, "exp over its normal range", 3.0),
        (dd_exp, mpmath.exp, "exp next to 0", 3.0),
        (dd_log, mpmath.log, "log over the whole range", 4.0),
        (dd_log, mpmath.log, "log next to 1", 6.0),
        (dd_sin_pi, mpmath.sinpi, "sin_pi up to 2^40", 5.0),
        (dd_sin_pi, mpmath.sinpi, "sin_pi next to integers", 5.0),
        (dd_sin_pi, mpmath.sinpi, "sin_pi next to half-integers", 5.0),
    ],
)
def test_function_agrees_with_mpmath(function, mpmath_function, draw_name, largest_106_bit_ulps):
    """Each function is within its bound of mpmath's value, in ulps of a 106-bit significand, on random arguments."""
    rng = random.Random(draw_name)
    for _ in range(_N_RANDOM_ARGUMENTS):
        # --- arrange ------------------
        x = _RANDOM_ARGUMENT_DRAWS[draw_name](rng)
        with mpmath.workdps(MPMATH_DIGITS):
            exact = mpmath_function(to_mpmath(x))

        # --- act ----------------------
        result = function(x)

        # --- assert -------------------
        assert error_in_106_bit_ulps(result, exact) <= largest_106_bit_ulps


@pytest.mark.parametrize(
    "x, expected",
    [
        (DoubleDouble(3.0, 0.0), 0.0),
        (DoubleDouble(-7.0, 0.0), 0.0),
        (DoubleDouble(2.0**60, 4.0), 0.0),
        (DoubleDouble(1.5 * 2.0**1000, 2.0**940), 0.0),
        (DoubleDouble(0.5, 0.0), 1.0),
        (DoubleDouble(-0.5, 0.0), -1.0),
        (DoubleDouble(1.5, 0.0), -1.0),
        (DoubleDouble(2.5, 0.0), 1.0),
        (DoubleDouble(2.0**60, 3.5), -1.0),
        (DoubleDouble(2.0**60 + 2.0**8, -1.5), 1.0),
    ],
)
def test_sin_pi_is_exact_at_integers_and_half_integers(x, expected):
    """`dd_sin_pi` is 0 at every integer and 1 or -1 at every half-integer, also where ``lo`` holds the fraction."""
    # --- act --------------------------
    result = dd_sin_pi(x)

    # --- assert -----------------------
    assert result == DoubleDouble(expected, 0.0)


@pytest.mark.parametrize(
    "function, mpmath_function, x, largest_106_bit_ulps",
    [
        (dd_sin_pi, mpmath.sinpi, DoubleDouble(2.0**60, 0.25), 5.0),
        (dd_sin_pi, mpmath.sinpi, DoubleDouble(2.0**53, -0.75), 5.0),
        (dd_sin_pi, mpmath.sinpi, DoubleDouble(1e17, 0.0001), 5.0),
        (dd_sin_pi, mpmath.sinpi, DoubleDouble(0.49999999999999994, 0.0), 5.0),
        (dd_sin_pi, mpmath.sinpi, DoubleDouble(-0.49999999999999994, -(2.0**-110)), 5.0),
        (dd_sin_pi, mpmath.sinpi, DoubleDouble(1.0 - 2.0**-53, 0.0), 5.0),
        (dd_exp, mpmath.exp, DoubleDouble(709.78, 0.0), 3.0),
        (dd_exp, mpmath.exp, DoubleDouble(-669.0, 0.0), 3.0),
        (dd_exp, mpmath.exp, DoubleDouble(1e-300, 0.0), 3.0),
        (dd_exp, mpmath.exp, DoubleDouble(-1e-300, 0.0), 3.0),
        (dd_exp, mpmath.exp, DoubleDouble(0.0, 0.0), 3.0),
    ],
)
def test_function_at_borderline_arguments(function, mpmath_function, x, largest_106_bit_ulps):
    """Each function stays within its bound at arguments that are hard to reduce exactly, such as one whose fraction is
    in ``lo``."""
    # --- arrange ----------------------
    with mpmath.workdps(MPMATH_DIGITS):
        exact = mpmath_function(to_mpmath(x))

    # --- act --------------------------
    result = function(x)

    # --- assert -----------------------
    assert error_in_106_bit_ulps(result, exact) <= largest_106_bit_ulps


@pytest.mark.parametrize("x", [-700.0, -720.0, -740.0, -745.1])
def test_exp_of_a_subnormal_result(x):
    """`dd_exp`'s ``hi`` is within 2 ulps of the result where that result is subnormal or close to it."""
    # --- arrange ----------------------
    with mpmath.workdps(MPMATH_DIGITS):
        exact = mpmath.exp(x)

    # --- act --------------------------
    result = dd_exp(DoubleDouble(x, 0.0))

    # --- assert -----------------------
    with mpmath.workdps(MPMATH_DIGITS):
        assert abs(mpmath.mpf(result.hi) - exact) <= max(mpmath.mpf(5e-324), abs(exact) * 2.0**-52)


@pytest.mark.parametrize(
    "function, x, expected",
    [
        (dd_sqrt, 0.0, 0.0),
        (dd_sqrt, math.inf, math.inf),
        (dd_sqrt, -1.0, math.nan),
        (dd_sqrt, math.nan, math.nan),
        (dd_exp, 709.8, math.inf),
        (dd_exp, math.inf, math.inf),
        (dd_exp, -745.3, 0.0),
        (dd_exp, -math.inf, 0.0),
        (dd_exp, math.nan, math.nan),
        (dd_log, 0.0, -math.inf),
        (dd_log, math.inf, math.inf),
        (dd_log, -1.0, math.nan),
        (dd_log, math.nan, math.nan),
        (dd_sin_pi, math.inf, math.nan),
        (dd_sin_pi, -math.inf, math.nan),
        (dd_sin_pi, math.nan, math.nan),
    ],
)
def test_function_at_the_edges_of_its_domain(function, x, expected):
    """Each function returns its limit at 0 and at infinity, and NaN outside its domain; ``lo`` is then 0 or NaN."""
    # --- act --------------------------
    result = function(DoubleDouble(x, 0.0))

    # --- assert -----------------------
    if math.isnan(expected):
        assert math.isnan(result.hi)
        assert math.isnan(result.lo)
    else:
        assert result == DoubleDouble(expected, 0.0)
