"""`hardy_z_minus_level` agrees with mpmath over its whole range and next to its roots, and is even in ``t``."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble
from sunnbear._core.utils.math_functions.special_functions.hardy_z import hardy_z_minus_level

_MPMATH_DIGITS = 40


def _mpmath_hardy_z(t: DoubleDouble) -> mpmath.mpf:
    """Return ``Z(t)`` at mpmath's present precision."""
    return mpmath.siegelz(mpmath.mpf(t.hi) + mpmath.mpf(t.lo))


@pytest.mark.parametrize(
    "t_low, t_high, n_arguments",
    [
        (0.0, 14.0, 100),  # Z is -|zeta(1/2 + i*t)|
        (14.0, 50.0, 100),
        (50.0, 60.0, 100),  # the lowest t of the Riemann-Siegel formula, which need the most correction terms
        (60.0, 1e4, 50),
        (1e4, 2.0**21, 10),
        (2.0**22.6, 2.0**22.7, 2),  # the sum has more terms than the table of logarithms
    ],
)
def test_hardy_z_agrees_with_mpmath(t_low, t_high, n_arguments):
    """The absolute error is at most 5e-15 in each range, with a level of 0 and with another level."""
    # --- arrange ----------------------
    rng = random.Random(t_low)
    arguments = [rng.uniform(t_low, t_high) for _ in range(n_arguments)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for t_hi in arguments:
            t = DoubleDouble(t_hi, rng.uniform(-0.5, 0.5) * math.ulp(t_hi))
            exact = _mpmath_hardy_z(t)
            for level in (0.0, 0.75):
                assert abs(mpmath.mpf(hardy_z_minus_level(t, level)) - (exact - level)) <= 5e-15, (t, level)


@pytest.mark.parametrize("level", [0.0, 0.5])
@pytest.mark.parametrize("root_guess", [56.45, 98.83, 1001.35, 7005.063, 7005.1005, 9877.783])
def test_hardy_z_keeps_its_accuracy_next_to_a_root(root_guess, level):
    """From 50 on, the absolute error is at most 3e-16 next to a point where ``Z`` is `level`.

    The 2 roots near 7005 lie 0.04 apart, and ``Z`` stays within 0.004 of 0 between them.
    """
    with mpmath.workdps(_MPMATH_DIGITS):
        # --- arrange ------------------
        if level == 0.0:
            root = mpmath.findroot(mpmath.siegelz, root_guess)
        else:
            # Z reaches the level between the root of Z and the next extremum
            root = mpmath.findroot(lambda t: mpmath.siegelz(t) - level, root_guess, tol=1e-25)
        arguments = [root + side * mpmath.mpf(10) ** -j for side in (-1, 0, 1) for j in (5, 8, 11, 14, 17)]

        # --- act / assert -------------
        for argument in arguments:
            t = DoubleDouble(float(argument), float(argument - mpmath.mpf(float(argument))))
            exact = _mpmath_hardy_z(t) - level
            assert abs(mpmath.mpf(hardy_z_minus_level(t, level)) - exact) <= 3e-16, argument


@pytest.mark.parametrize("t", [0.5, 20.0, 60.0])
def test_hardy_z_is_even(t):
    """``Z(-t)`` equals ``Z(t)``, also in the last bit, for a `t` in each range of the function."""
    assert hardy_z_minus_level(DoubleDouble(-t, 1e-17), 0.25) == hardy_z_minus_level(DoubleDouble(t, -1e-17), 0.25)


@pytest.mark.parametrize("t", [math.inf, -math.inf, math.nan])
def test_hardy_z_is_nan_for_an_argument_that_is_not_finite(t):
    """The result is NaN for an infinite argument and for NaN."""
    assert math.isnan(hardy_z_minus_level(DoubleDouble(t, 0.0), 0.0))
