from fractions import Fraction

import mpmath
import pytest

from sunnbear._core.utils.double_double import DD_PI, DoubleDouble

from .helpers import MPMATH_DIGITS, to_mpmath


@pytest.mark.parametrize(
    "value",
    [Fraction(1, 3), Fraction(-1, 10), Fraction(10**40 + 1, 7), Fraction(1), Fraction(0)],
)
def test_from_fraction_is_normalized_and_within_2_pow_minus_106(value):
    """`from_fraction` returns ``hi`` rounded to the nearest float64, and ``hi + lo`` within 2^-106 of the value."""
    # --- act --------------------------
    x = DoubleDouble.from_fraction(value)

    # --- assert -----------------------
    assert x.hi == float(value)
    assert abs(Fraction(x.hi) + Fraction(x.lo) - value) <= abs(value) * Fraction(2) ** -106


def test_dd_pi_is_pi_within_2_pow_minus_106():
    """`DD_PI` is normalized and within 2^-106 of pi."""
    with mpmath.workdps(MPMATH_DIGITS):
        assert DD_PI.hi == float(mpmath.pi)
        assert abs(to_mpmath(DD_PI) - mpmath.pi) <= mpmath.pi * mpmath.mpf(2) ** -106
