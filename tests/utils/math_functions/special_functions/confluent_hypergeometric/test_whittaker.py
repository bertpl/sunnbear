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


# These are the highest parameters for which both functions are verified.
_HIGHEST_KAPPA = 30
_HIGHEST_MU = 10


@pytest.mark.parametrize(
    "function, mpmath_function", [(dd_whittaker_m, mpmath.whitm), (dd_whittaker_w, mpmath.whitw)], ids=["M", "W"]
)
@pytest.mark.parametrize("lowest_x, highest_x", [(2.0**-45, 1.0), (1.0, 25.0), (25.0, 690.0)])
def test_functions_agree_with_mpmath(function, mpmath_function, lowest_x, highest_x):
    """Each function has a relative error below 1e-17 in each range of `x`, for random parameters."""
    # --- arrange ----------------------
    rng = random.Random(highest_x)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        # rounding errors of multiples of 0.05 often put mu - kappa + 1/2 within 1e-15 of a whole number, but not on it
        kappa = rng.randint(0, 20 * _HIGHEST_KAPPA) * 0.05
        mu = rng.randint(0, 20 * _HIGHEST_MU) * 0.05
        x = lowest_x * (highest_x / lowest_x) ** rng.random()
        arguments.append((kappa, mu, DoubleDouble(x, rng.uniform(-0.5, 0.5) * math.ulp(x))))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for kappa, mu, x in arguments:
            exact = mpmath_function(kappa, mu, to_mpmath(x))
            assert abs(to_mpmath(function(kappa, mu, x)) / exact - 1) <= 1e-17, (kappa, mu, x)


def test_dd_whittaker_w_agrees_with_mpmath_on_the_far_tail():
    """`dd_whittaker_w` has a relative error below 1e-17 up to ``x = 800``, for random parameters."""
    # --- arrange ----------------------
    rng = random.Random(800)

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for _ in range(_N_RANDOM_ARGUMENTS):
            kappa, mu, x = (
                rng.uniform(0.0, _HIGHEST_KAPPA),
                rng.randint(0, 4 * _HIGHEST_MU) / 4,
                rng.uniform(690.0, 800.0),
            )
            exact = mpmath.whitw(kappa, mu, x)
            result = dd_whittaker_w(kappa, mu, DoubleDouble(x, 0.0))
            assert abs(to_mpmath(result) / exact - 1) <= 1e-17, (kappa, mu, x)


def test_dd_whittaker_m_agrees_with_mpmath_until_kummers_function_overflows():
    """For an `x` from 690 to 1024, `dd_whittaker_m` has a relative error below 1e-17, or is not finite, because its
    factor, Kummer's function, overflows float64."""
    # --- arrange ----------------------
    rng = random.Random(1024)
    n_finite = 0

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for _ in range(_N_RANDOM_ARGUMENTS):
            kappa, mu, x = (
                rng.uniform(0.0, _HIGHEST_KAPPA),
                rng.randint(0, 4 * _HIGHEST_MU) / 4,
                rng.uniform(690.0, 1024.0),
            )
            result = dd_whittaker_m(kappa, mu, DoubleDouble(x, 0.0))
            if math.isfinite(result.hi):
                n_finite += 1
                assert abs(to_mpmath(result) / mpmath.whitm(kappa, mu, x) - 1) <= 1e-17, (kappa, mu, x)
            else:
                assert abs(mpmath.hyp1f1(mu - kappa + 0.5, 1.0 + 2.0 * mu, x)) > 1e300, (kappa, mu, x)
    assert 0 < n_finite < _N_RANDOM_ARGUMENTS


@pytest.mark.parametrize("relative_distance", [-1e-3, 1e-6, -1e-9, 1e-12])
@pytest.mark.parametrize(
    "function, mpmath_function, kappa, mu, zero",
    [
        (dd_whittaker_m, mpmath.whitm, 3.3, 0.0, 0.4413341510631424),
        (dd_whittaker_m, mpmath.whitm, 29.4, 0.4, 23.469673913528812),
        (dd_whittaker_m, mpmath.whitm, 24.7, 10.0, 93.42504502820101),
        (dd_whittaker_w, mpmath.whitw, 12.8, 0.1, 0.002033306473006696),
        (dd_whittaker_w, mpmath.whitw, 3.5, 0.45, 2.2373040690444332),
        (dd_whittaker_w, mpmath.whitw, 24.0, 5.0, 50.93262723066289),
        (dd_whittaker_w, mpmath.whitw, 29.8, 10.0, 33.72165324506733),
    ],
)
def test_functions_next_to_a_zero(function, mpmath_function, kappa, mu, zero, relative_distance):
    """Next to a zero, the error of each function is at most the effect on the function of a relative change of
    1e-19 in `x`."""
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
