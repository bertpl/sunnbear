"""`dd_whittaker_m` and `dd_whittaker_w` agree with mpmath."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble
from sunnbear._core.utils.math_functions import dd_whittaker_m, dd_whittaker_w
from tests.utils.double_double.helpers import to_mpmath

_MPMATH_DIGITS = 50
_N_RANDOM_ARGUMENTS = 60

# Each entry holds a function, mpmath's function, and the largest ``kappa`` and ``mu``.
_WHITTAKER_M_FUNCTIONS_AND_LIMITS = (dd_whittaker_m, mpmath.whitm, 30, 10)
_WHITTAKER_W_FUNCTIONS_AND_LIMITS = (dd_whittaker_w, mpmath.whitw, 25, 5)


@pytest.mark.parametrize(
    "function, mpmath_function, highest_kappa, highest_mu",
    [_WHITTAKER_M_FUNCTIONS_AND_LIMITS, _WHITTAKER_W_FUNCTIONS_AND_LIMITS],
    ids=["M", "W"],
)
@pytest.mark.parametrize("lowest_x, highest_x", [(2.0**-45, 1.0), (1.0, 25.0), (25.0, 690.0)])
def test_functions_agree_with_mpmath(function, mpmath_function, highest_kappa, highest_mu, lowest_x, highest_x):
    """Each function has a relative error below 1e-17 in each range of `x`, for random parameters.

    The test draws `kappa` and `mu` as multiples of 0.05, because their rounding errors often put
    ``mu - kappa + 1/2`` within 1e-15 of a whole number, but not on it.
    """
    # --- arrange ----------------------
    rng = random.Random(highest_x)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        kappa = rng.randint(0, 20 * highest_kappa) * 0.05
        mu = rng.randint(0, 20 * highest_mu) * 0.05
        x = lowest_x * (highest_x / lowest_x) ** rng.random()
        arguments.append((kappa, mu, DoubleDouble(x, rng.uniform(-0.5, 0.5) * math.ulp(x))))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for kappa, mu, x in arguments:
            exact = mpmath_function(kappa, mu, to_mpmath(x))
            assert abs(to_mpmath(function(kappa, mu, x)) / exact - 1) <= 1e-17, (kappa, mu, x)


@pytest.mark.parametrize("relative_distance", [-1e-3, 1e-6, -1e-9, 1e-12])
@pytest.mark.parametrize(
    "function, mpmath_function, kappa, mu, zero",
    [
        (*_WHITTAKER_M_FUNCTIONS_AND_LIMITS[:2], 3.3, 0.0, 0.4413341510631424),
        (*_WHITTAKER_M_FUNCTIONS_AND_LIMITS[:2], 29.4, 0.4, 23.469673913528812),
        (*_WHITTAKER_M_FUNCTIONS_AND_LIMITS[:2], 24.7, 10.0, 93.42504502820101),
        (*_WHITTAKER_W_FUNCTIONS_AND_LIMITS[:2], 12.8, 0.1, 0.002033306473006696),
        (*_WHITTAKER_W_FUNCTIONS_AND_LIMITS[:2], 3.5, 0.45, 2.2373040690444332),
        (*_WHITTAKER_W_FUNCTIONS_AND_LIMITS[:2], 24.0, 5.0, 50.93262723066289),
    ],
)
def test_functions_next_to_a_zero(function, mpmath_function, kappa, mu, zero, relative_distance):
    """Next to a zero, the error of each function is at most the effect on it of a relative change of 1e-19 in `x`."""
    # --- arrange ----------------------
    x = zero * (1.0 + relative_distance)
    with mpmath.workdps(_MPMATH_DIGITS):
        exact = mpmath_function(kappa, mu, x)

    # --- act --------------------------
    result = function(kappa, mu, DoubleDouble(x, 0.0))

    # --- assert -----------------------
    assert abs(to_mpmath(result) / exact - 1) <= 1e-19 / abs(relative_distance)


@pytest.mark.parametrize(
    "function, kappa, mu, x, expected",
    [
        (dd_whittaker_m, 2.5, 2.0, 4.0, 32.0 * math.exp(-2.0)),  # x^kappa*exp(-x/2) for kappa = mu + 1/2
        (dd_whittaker_m, 0.0, 0.5, 100.0, 2.0 * math.sinh(50.0)),
        (dd_whittaker_w, 2.5, 2.0, 4.0, 32.0 * math.exp(-2.0)),
        (dd_whittaker_w, 0.0, 0.5, 1200.0, math.exp(-600.0)),
        (dd_whittaker_w, 0.5, 0.0, 1e200, 0.0),
    ],
)
def test_functions_at_special_values(function, kappa, mu, x, expected):
    """Each function equals an elementary function at some parameters, and `dd_whittaker_w` underflows to 0."""
    assert function(kappa, mu, DoubleDouble(x, 0.0)).hi == pytest.approx(expected, rel=1e-15, abs=0.0)


def test_dd_whittaker_m_is_not_finite_at_an_overflow():
    """`dd_whittaker_m` is not finite where Kummer's function overflows float64, although its own value does not."""
    assert not math.isfinite(dd_whittaker_m(1.2, 0.25, DoubleDouble(730.0, 0.0)).hi)
