"""This module holds the shared helpers of the double-double package's tests."""

import random
from fractions import Fraction

import mpmath

from sunnbear._core.utils.double_double import DoubleDouble

# The tests compare with mpmath at this many decimal digits, about 166 bits.
MPMATH_DIGITS = 50


def to_mpmath(x: DoubleDouble) -> mpmath.mpf:
    """Return ``x.hi + x.lo`` as an mpmath number, at `MPMATH_DIGITS` digits."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath.mpf(x.hi) + mpmath.mpf(x.lo)


def error_in_106_bit_ulps(x: DoubleDouble, exact: mpmath.mpf) -> float:
    """Return the distance from `x` to `exact` in ulps of a 106-bit significand at the magnitude of `exact`.

    For ``exact`` in ``[2^(e-1), 2^e)``, an ulp is ``2^(e-106)``, so a relative error of ``2^-106`` is between 0.5 and
    1 ulp. An `exact` of 0 gives 0 ulps for an `x` of 0, and infinity otherwise.
    """
    with mpmath.workdps(MPMATH_DIGITS):
        if exact == 0:
            if x.hi == 0.0 and x.lo == 0.0:
                return 0.0
            else:
                return float("inf")
        else:
            _, e = mpmath.frexp(exact)
            return float(abs(to_mpmath(x) - exact) / mpmath.ldexp(1, e - 106))


def random_float(rng: random.Random, *, smallest_exponent: int, largest_exponent: int) -> float:
    """Return a float64 of random sign, with a random significand and a random exponent in the given range."""
    value = rng.uniform(1.0, 2.0) * 2.0 ** rng.randint(smallest_exponent, largest_exponent)
    if rng.random() < 0.5:
        return -value
    else:
        return value


def random_double_double(rng: random.Random, *, smallest_exponent: int, largest_exponent: int) -> DoubleDouble:
    """Return a normalized double-double of random sign whose ``hi`` has an exponent in the given range.

    Its ``lo`` is a random fraction of an ulp of ``hi``, so that every bit of the 106 is random.
    """
    hi = random_float(rng, smallest_exponent=smallest_exponent, largest_exponent=largest_exponent)
    return DoubleDouble.from_fraction(Fraction(hi) + Fraction(rng.uniform(-1.0, 1.0) * hi * 2.0**-53))
