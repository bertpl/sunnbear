"""`dd_tricomi_u` agrees with mpmath."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble, two_sum
from sunnbear._core.utils.math_functions import dd_tricomi_u
from sunnbear._core.utils.math_functions.special_functions.confluent_hypergeometric import tricomi_u_connection_formula
from tests.utils.double_double.helpers import to_mpmath

_MPMATH_DIGITS = 50
_N_RANDOM_ARGUMENTS = 60

# Each entry describes 1 regime: the range of ``a``, and the range of ``x``; the docstring of the module `tricomi_u`
# describes the regimes. Between 20 and about 300, the parameters decide whether the expansion for a large argument or
# Miller's recurrence applies.
_REGIMES = {
    "connection formula, a < 0": ((-30, 0), (2.0**-45, 10.0)),
    "connection formula, a > 0": ((0, 30), (2.0**-45, 0.5)),
    "Temme's sum": ((-30, 0), (10.0, 20.0)),
    "Wronskian": ((0, 30), (0.5, 20.0)),
    "Temme's sum or expansion": ((-30, 0), (20.0, 300.0)),
    "Wronskian or expansion": ((0, 30), (20.0, 300.0)),
    "expansion": ((-30, 30), (300.0, 2.0**42)),
}


@pytest.mark.parametrize("regime", list(_REGIMES))
def test_dd_tricomi_u_agrees_with_mpmath(regime):
    """`dd_tricomi_u` has a relative error below 1e-17 in each regime, for random parameters, also with an `a` or an
    ``a - b + 1`` next to a whole number."""
    # --- arrange ----------------------
    rng = random.Random(regime)
    (lowest_a, highest_a), (lowest_x, highest_x) = _REGIMES[regime]
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        b = rng.choice([float(rng.randint(1, 10)), rng.randint(4, 40) / 4, rng.randint(1, 9) + rng.uniform(0.05, 0.95)])
        integer = float(rng.randint(lowest_a + 1, highest_a - 1))
        a = rng.choice(
            [
                DoubleDouble(rng.uniform(lowest_a, highest_a), 0.0),
                two_sum(integer, rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-60.0, -20.0)),
                DoubleDouble(integer + b % 1.0, 0.0),
            ]
        )
        x = lowest_x * (highest_x / lowest_x) ** rng.random()
        arguments.append((a, DoubleDouble(b, 0.0), DoubleDouble(x, rng.uniform(-0.5, 0.5) * math.ulp(x))))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for a, b, x in arguments:
            exact = mpmath.hyperu(to_mpmath(a), to_mpmath(b), to_mpmath(x))
            assert abs(to_mpmath(dd_tricomi_u(a, b, x)) / exact - 1) <= 1e-17, (a, b, x)


@pytest.mark.parametrize("relative_distance", [-1e-3, 1e-6, -1e-9, 1e-12])
@pytest.mark.parametrize(
    "a, b, zero",
    [
        (-0.5, 1.0, 0.19530362285708724),
        (-18.5, 1.05, 0.012243287525600697),
        (-24.3, 10.0, 4.137007601863782),
        (-24.3, 9.75, 10.743846890758874),
        (-8.3, 2.25, 13.217808244925655),
        (-21.7, 9.25, 75.83926444687766),
        (-29.9, 10.0, 30.45960310493966),
    ],
)
def test_dd_tricomi_u_next_to_a_zero(a, b, zero, relative_distance):
    """Next to a zero, the error of `dd_tricomi_u` is at most the effect on ``U`` of a relative change of 1e-20 in
    `x`."""
    # --- arrange ----------------------
    x = zero * (1.0 + relative_distance)
    with mpmath.workdps(_MPMATH_DIGITS):
        exact = mpmath.hyperu(a, b, x)

    # --- act --------------------------
    result = dd_tricomi_u(DoubleDouble(a, 0.0), DoubleDouble(b, 0.0), DoubleDouble(x, 0.0))

    # --- assert -----------------------
    assert abs(to_mpmath(result) / exact - 1) <= 1e-20 / abs(relative_distance)


@pytest.mark.parametrize("x", [0.5, 5.0, 15.0, 30.0])
@pytest.mark.parametrize("b", [1.0, 2.5])
@pytest.mark.parametrize("a", [-(2.0**-450), 2.0**-450])
def test_dd_tricomi_u_at_a_tiny_a(a, b, x):
    """At a tiny `a`, `dd_tricomi_u` is accurate, although Miller's recurrence divides by `a`, and by its square for a
    `b` of 1.

    At these arguments, ``U(a, b, x)`` agrees with 1 in about its first 135 digits.
    """
    # --- act --------------------------
    result = dd_tricomi_u(DoubleDouble(a, 0.0), DoubleDouble(b, 0.0), DoubleDouble(x, 0.0))

    # --- assert -----------------------
    assert abs(to_mpmath(result) - 1) <= 1e-22


@pytest.mark.parametrize(
    "a, b, x, expected",
    [
        (0.0, 2.5, 3.0, 1.0),
        (-1.0, 2.5, 4.0, 1.5),  # x - b
        (-1.0, 2.5, 2.0**41, 2.0**41 - 2.5),
        (-2.0, 1.0, 5.0, 7.0),  # x^2 - 2*(b + 1)*x + b*(b + 1)
        (-2.0, 1.0, 1.0, -1.0),
        (2.5, 3.5, 4.0, 2.0**-5),  # x^(-a) for b = a + 1
        (0.5, 1.5, 2.0**-40, 2.0**20),
        (0.5, 2.5, 0.25, 6.0),  # x^(-a)*(1 + a/x) for b = a + 2
        (-0.5, 1.5, 4.0, 1.75),
    ],
)
def test_dd_tricomi_u_where_it_is_a_polynomial(a, b, x, expected):
    """Where `a` or ``a - b + 1`` is 0, -1, -2, ..., `dd_tricomi_u` is a polynomial, or such a polynomial
    times a power of `x`."""
    # --- act --------------------------
    result = dd_tricomi_u(DoubleDouble(a, 0.0), DoubleDouble(b, 0.0), DoubleDouble(x, 0.0))

    # --- assert -----------------------
    assert result.hi == pytest.approx(expected, rel=1e-15, abs=0.0)


def test_dd_tricomi_u_is_not_finite_at_an_overflow():
    """`dd_tricomi_u` is not finite where ``U(a, b, x)`` overflows float64."""
    assert not math.isfinite(dd_tricomi_u(DoubleDouble(0.3, 0.0), DoubleDouble(9.5, 0.0), DoubleDouble(1e-40, 0.0)).hi)


def test_euler_mascheroni_is_mpmath_value():
    """`_EULER_MASCHERONI` is normalized, and within 2^-106 of mpmath's value, relatively."""
    # --- arrange ----------------------
    constant = tricomi_u_connection_formula._EULER_MASCHERONI

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        assert abs(to_mpmath(constant) / mpmath.euler - 1) <= 2.0**-106
    assert constant.hi + constant.lo == constant.hi
