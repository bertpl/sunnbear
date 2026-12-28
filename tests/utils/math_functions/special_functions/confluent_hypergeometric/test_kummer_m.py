"""`dd_kummer_m` agrees with mpmath."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble, two_sum
from sunnbear._core.utils.math_functions import dd_kummer_m
from tests.utils.double_double.helpers import to_mpmath

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 60

# Each entry describes 1 regime as a range of ``x``; the docstring of the module `kummer_m` describes the regimes.
# Between 25 and about 300, the parameters decide whether the expansion for a large argument or the power series
# applies.
_REGIMES = {
    "power series, x > 0": (2.0**-45, 25.0),
    "power series, x < 0": (-25.0, -(2.0**-45)),
    "power series or expansion, x > 0": (25.0, 100.0),
    "power series or expansion, x < 0": (-100.0, -25.0),
    "mostly expansion, x > 0": (100.0, 600.0),
    "mostly expansion, x < 0": (-(2.0**41), -100.0),
}


@pytest.mark.parametrize("regime", list(_REGIMES))
def test_dd_kummer_m_agrees_with_mpmath(regime):
    """`dd_kummer_m` has a relative error below 1e-17 in each regime, or 1e-15 for an `a` below -25, for random
    parameters, also with an `a` next to a whole number."""
    # --- arrange ----------------------
    rng = random.Random(regime)
    lowest_x, highest_x = _REGIMES[regime]
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        integer = float(rng.randint(-29, 29))
        a = rng.choice(
            [
                DoubleDouble(rng.uniform(-30.0, 30.0), 0.0),
                DoubleDouble(integer + 0.25, 0.0),
                two_sum(integer, rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-60.0, -20.0)),
            ]
        )
        b = DoubleDouble(
            rng.choice([rng.randint(1, 80) / 4, rng.uniform(0.25, 20.0), 10.0 ** rng.uniform(-12.0, -0.6)]), 0.0
        )
        x = lowest_x * (highest_x / lowest_x) ** rng.random()
        arguments.append((a, b, DoubleDouble(x, rng.uniform(-0.5, 0.5) * math.ulp(x))))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for a, b, x in arguments:
            exact = mpmath.hyp1f1(to_mpmath(a), to_mpmath(b), to_mpmath(x))
            # where b - a is 0, -1, -2, ..., M(a, b, x) falls as exp(x) for x < 0, and underflows
            if abs(exact) > 1e-290:
                if a.hi < -25.0:
                    highest_error = 1e-15
                else:
                    highest_error = 1e-17
                assert abs(to_mpmath(dd_kummer_m(a, b, x)) / exact - 1) <= highest_error, (a, b, x)


@pytest.mark.parametrize("relative_distance", [-1e-3, 1e-6, -1e-9, 1e-12])
@pytest.mark.parametrize(
    "a, b, zero, highest_error_as_relative_change_of_x",
    [
        (-0.5, 1.0, 1.579956842687136, 1e-19),
        (-14.3, 3.0, 9.841518817534514, 1e-19),
        (-24.5, 17.5, 33.938758934838276, 1e-19),
        (-24.5, 17.5, 76.73973424627947, 1e-19),
        (-29.9, 20.0, 41.12492889992608, 1e-16),
        (3.5, 1.0, -8.073078379864475, 1e-19),
        (19.2, 4.8, -61.388028008100264, 1e-19),
        (29.9, 0.25, -20.81379631049781, 1e-19),
        (-(2.0**-20), 1.0, 16.605730062829668, 1e-19),
    ],
)
def test_dd_kummer_m_next_to_a_zero(a, b, zero, highest_error_as_relative_change_of_x, relative_distance):
    """Next to a zero, the error of `dd_kummer_m` is at most the effect on ``M`` of a relative change of
    ``highest_error_as_relative_change_of_x`` in `x`, which is 1e-19, or 1e-16 for an `a` below -25."""
    # --- arrange ----------------------
    x = zero * (1.0 + relative_distance)
    with mpmath.workdps(_MPMATH_DIGITS):
        exact = mpmath.hyp1f1(a, b, x)

    # --- act --------------------------
    result = dd_kummer_m(DoubleDouble(a, 0.0), DoubleDouble(b, 0.0), DoubleDouble(x, 0.0))

    # --- assert -----------------------
    assert abs(to_mpmath(result) / exact - 1) <= highest_error_as_relative_change_of_x / abs(relative_distance)


@pytest.mark.parametrize("x", [-(2.0**41), -300.0, -1.0, 100.0, 400.0])
@pytest.mark.parametrize("a", [-(2.0**-500), 2.0**-500])
def test_dd_kummer_m_at_a_tiny_a(a, x):
    """At a tiny `a`, `dd_kummer_m` keeps the term ``a*exp(x)*...``, which exceeds 1 for a large `x`."""
    # --- arrange ----------------------
    # at 60 digits, mpmath would lose `a` next to 1
    with mpmath.workdps(260):
        exact = mpmath.hyp1f1(a, 2.5, x)

    # --- act --------------------------
    result = dd_kummer_m(DoubleDouble(a, 0.0), DoubleDouble(2.5, 0.0), DoubleDouble(x, 0.0))

    # --- assert -----------------------
    assert abs(to_mpmath(result) / exact - 1) <= 1e-17


@pytest.mark.parametrize(
    "a, b, x, expected",
    [
        (3.5, 2.0, 0.0, 1.0),
        (0.0, 2.0, 300.0, 1.0),
        (0.0, 2.0, -(2.0**41), 1.0),
        (-2.0, 3.0, 12.0, 5.0),  # 1 - 2*x/3 + x^2/12
        (-2.0, 3.0, 1200.0, 119201.0),
        (-2.0, 3.0, -1200.0, 120801.0),
        (1.0, 2.0, 2.0, 0.5 * math.expm1(2.0)),  # (exp(x) - 1)/x
        (1.0, 2.0, -(2.0**41), 2.0**-41),
        (2.5, 2.5, 30.0, math.exp(30.0)),  # exp(x)
        (2.5, 2.5, -30.0, math.exp(-30.0)),
        (2.5, 2.5, -(2.0**41), 0.0),
    ],
)
def test_dd_kummer_m_at_special_values(a, b, x, expected):
    """`dd_kummer_m` is 1 at ``x = 0``, and equals a polynomial or an elementary function at some whole parameters."""
    # --- act --------------------------
    result = dd_kummer_m(DoubleDouble(a, 0.0), DoubleDouble(b, 0.0), DoubleDouble(x, 0.0))

    # --- assert -----------------------
    assert result.hi == pytest.approx(expected, rel=1e-15, abs=0.0)


@pytest.mark.parametrize("a, x", [(0.5, 730.0), (0.5, 1e4), (math.nan, 1.0), (math.nan, 30.0)])
def test_dd_kummer_m_is_not_finite_at_an_overflow_or_a_nan(a, x):
    """`dd_kummer_m` is not finite where ``M(a, b, x)`` overflows float64, in either regime, and for a NaN."""
    assert not math.isfinite(dd_kummer_m(DoubleDouble(a, 0.0), DoubleDouble(2.0, 0.0), DoubleDouble(x, 0.0)).hi)
