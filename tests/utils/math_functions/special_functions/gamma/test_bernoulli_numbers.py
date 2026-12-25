from fractions import Fraction

import mpmath

from sunnbear._core.utils.math_functions.special_functions.gamma.bernoulli_numbers import (
    BERNOULLI_NUMBERS_B2_B4_TO_B30,
)


def test_bernoulli_numbers_are_the_mpmath_values():
    """`BERNOULLI_NUMBERS_B2_B4_TO_B30` holds the Bernoulli numbers B_2, B_4, ..., B_30, as mpmath computes them
    exactly."""
    # --- arrange ----------------------
    expected = [Fraction(*(int(part) for part in mpmath.bernfrac(2 * k))) for k in range(1, 16)]

    # --- assert -----------------------
    assert list(BERNOULLI_NUMBERS_B2_B4_TO_B30) == expected
