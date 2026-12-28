"""`cosine_and_sine_of_double_double` agrees with mpmath for small and large angles, and next to zeros of either value."""

import random
from fractions import Fraction

import mpmath
import pytest

from sunnbear._core.utils.double_double import DD_PI, DoubleDouble, cosine_and_sine_of_double_double

from .helpers import MPMATH_DIGITS, to_mpmath

_N_RANDOM_ANGLES = 1000


@pytest.mark.parametrize("log2_lowest, log2_highest", [(-60.0, 0.0), (0.0, 10.0), (10.0, 50.0)])
def test_cosine_and_sine_agree_with_mpmath(log2_lowest, log2_highest):
    """Both values are within an absolute error of 2.5e-16 of mpmath's, for angles of both signs up to 2^50."""
    # --- arrange ----------------------
    rng = random.Random(log2_highest)

    # --- act / assert -----------------
    with mpmath.workdps(MPMATH_DIGITS):
        for _ in range(_N_RANDOM_ANGLES):
            hi = rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(log2_lowest, log2_highest)
            angle = DoubleDouble.from_fraction(Fraction(hi) * (1 + Fraction(rng.uniform(-1.0, 1.0)) / 2**53))
            cosine, sine = cosine_and_sine_of_double_double(angle)
            assert abs(cosine - mpmath.cos(to_mpmath(angle))) <= 2.5e-16, angle
            assert abs(sine - mpmath.sin(to_mpmath(angle))) <= 2.5e-16, angle


@pytest.mark.parametrize("n_quarter_turns", [-3, -1, 1, 2, 3, 4, 7, 1000, 1001, 2**40 + 1])
@pytest.mark.parametrize("log2_distance", [-10, -40, -60])
def test_cosine_and_sine_keep_their_relative_accuracy_next_to_their_zeros(n_quarter_turns, log2_distance):
    """Next to a multiple of ``pi/2``, the value that is close to 0 is within a relative error of 1e-15 of mpmath's,
    plus 2e-32 times the angle.

    The 2nd term allows for the error of a multiple of ``pi`` that is held as a double-double.
    """
    # --- arrange ----------------------
    pi = Fraction(DD_PI.hi) + Fraction(DD_PI.lo)
    angle = DoubleDouble.from_fraction(n_quarter_turns * pi / 2 + Fraction(2) ** log2_distance)

    # --- act --------------------------
    cosine, sine = cosine_and_sine_of_double_double(angle)

    # --- assert -----------------------
    with mpmath.workdps(MPMATH_DIGITS):
        if n_quarter_turns % 2 == 0:
            value, exact = sine, mpmath.sin(to_mpmath(angle))
        else:
            value, exact = cosine, mpmath.cos(to_mpmath(angle))
        assert abs(value - exact) <= 1e-15 * abs(exact) + 2e-32 * abs(angle.hi)
