from fractions import Fraction

import pytest

from sunnbear._core.utils.double_double import DoubleDouble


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
