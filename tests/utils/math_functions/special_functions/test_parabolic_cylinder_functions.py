"""`dd_parabolic_cylinder_d` and `dd_parabolic_cylinder_v` agree with mpmath."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble
from sunnbear._core.utils.math_functions import dd_parabolic_cylinder_d, dd_parabolic_cylinder_v
from tests.utils.double_double.helpers import to_mpmath

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 40

_PARABOLIC_CYLINDER_D_FUNCTIONS = (dd_parabolic_cylinder_d, mpmath.pcfd)
_PARABOLIC_CYLINDER_V_FUNCTIONS = (dd_parabolic_cylinder_v, mpmath.pcfv)
_LOWEST_AND_HIGHEST_NU = (-30, 40)
_LOWEST_AND_HIGHEST_ALPHA = (-40, 30)

# Each entry describes 1 regime: the function, mpmath's function, the range of the order, and the range of ``x``; the
# docstring of the module `parabolic_cylinder_functions` describes the regimes. In each range of ``x``, every value is
# finite, and above 1e-290 in magnitude.
_REGIMES = {
    "D, next to 0": (*_PARABOLIC_CYLINDER_D_FUNCTIONS, _LOWEST_AND_HIGHEST_NU, (-0.01, 0.01)),
    "D, x > 0": (*_PARABOLIC_CYLINDER_D_FUNCTIONS, _LOWEST_AND_HIGHEST_NU, (0.01, 45.0)),
    "D, x < 0, V from power series": (*_PARABOLIC_CYLINDER_D_FUNCTIONS, _LOWEST_AND_HIGHEST_NU, (-8.0, -0.01)),
    "D, x < 0, V from the expansion": (*_PARABOLIC_CYLINDER_D_FUNCTIONS, _LOWEST_AND_HIGHEST_NU, (-50.0, -8.0)),
    "V, next to 0": (*_PARABOLIC_CYLINDER_V_FUNCTIONS, _LOWEST_AND_HIGHEST_ALPHA, (-0.01, 0.01)),
    "V, x > 0, from power series": (*_PARABOLIC_CYLINDER_V_FUNCTIONS, _LOWEST_AND_HIGHEST_ALPHA, (0.01, 8.0)),
    "V, x > 0, from the expansion": (*_PARABOLIC_CYLINDER_V_FUNCTIONS, _LOWEST_AND_HIGHEST_ALPHA, (8.0, 48.0)),
    "V, x < 0, V from power series": (*_PARABOLIC_CYLINDER_V_FUNCTIONS, _LOWEST_AND_HIGHEST_ALPHA, (-8.0, -0.01)),
    "V, x < 0, V from the expansion": (*_PARABOLIC_CYLINDER_V_FUNCTIONS, _LOWEST_AND_HIGHEST_ALPHA, (-45.0, -8.0)),
}


@pytest.mark.parametrize("regime", list(_REGIMES))
def test_functions_agree_with_mpmath(regime):
    """Each function has a relative error below 1e-16 in each regime, for a random `x`, which is not next to a zero."""
    # --- arrange ----------------------
    rng = random.Random(regime)
    function, mpmath_function, (lowest_order, highest_order), x_range = _REGIMES[regime]
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        # the order is an integer, a half-integer, any real order, or an order close to an integer
        integer = rng.randint(lowest_order, highest_order - 1)
        order = rng.choice(
            [
                float(integer),
                integer + 0.5,
                rng.uniform(lowest_order, highest_order),
                integer + 2.0 ** rng.uniform(-40.0, -10.0),
            ]
        )
        x = rng.uniform(*x_range)
        arguments.append((order, DoubleDouble(x, rng.uniform(-0.5, 0.5) * math.ulp(x))))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for order, x in arguments:
            exact = mpmath_function(order, to_mpmath(x))
            assert abs(to_mpmath(function(order, x)) / exact - 1) <= 1e-16, (order, x)


@pytest.mark.parametrize(
    "function, mpmath_function, order, approximate_zero",
    [
        (*_PARABOLIC_CYLINDER_D_FUNCTIONS, 7.3, 3.87),
        (*_PARABOLIC_CYLINDER_D_FUNCTIONS, 7.3, -3.43),
        (*_PARABOLIC_CYLINDER_D_FUNCTIONS, 2.0**-60, -9.26),
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, -7.3, 4.55),
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, -29.4, 8.95),
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, -7.3, -3.22),
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, 5.3, -0.1),
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, -(2.0**-60), -8.95),
    ],
)
def test_functions_next_to_a_zero(function, mpmath_function, order, approximate_zero):
    """Next to a zero, the error of each function is at most the effect on the function of a relative change of
    1e-19 in `x`."""
    with mpmath.workdps(_MPMATH_DIGITS):
        # --- arrange ------------------
        zero = mpmath.findroot(lambda t: mpmath_function(order, t), approximate_zero)

        for relative_distance in (-1e-3, -1e-6, -1e-9, -1e-12, 1e-12, 1e-9, 1e-6, 1e-3):
            x = float(zero * (1 + mpmath.mpf(relative_distance)))
            exact = mpmath_function(order, mpmath.mpf(x))

            # --- act ------------------
            result = function(order, DoubleDouble(x, 0.0))

            # --- assert ---------------
            assert abs(to_mpmath(result) / exact - 1) <= 1e-19 / abs(relative_distance), relative_distance


@pytest.mark.parametrize(
    "function, mpmath_function, order, x",
    [
        # V falls to 0 on the left at a whole order, while its 2 power series grow
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, 0.0, -7.9),
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, 3.0, -7.9),
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, 3.0, -8.1),
        (*_PARABOLIC_CYLINDER_D_FUNCTIONS, 3.0, -36.0),
        # at a tiny order, the function is a term that does not grow on the left, plus a tiny multiple of one that does
        (*_PARABOLIC_CYLINDER_D_FUNCTIONS, 2.0**-450, -36.0),
        (*_PARABOLIC_CYLINDER_D_FUNCTIONS, 2.0**-450, 36.0),
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, -(2.0**-450), -36.0),
        # V(29.5, 51) overflows
        (*_PARABOLIC_CYLINDER_D_FUNCTIONS, -30.0, -51.0),
        # U(29, 49.5) is subnormal
        (*_PARABOLIC_CYLINDER_V_FUNCTIONS, 29.0, -49.5),
    ],
)
def test_functions_at_hard_arguments(function, mpmath_function, order, x):
    """Each function keeps a relative error below 1e-16 where terms cancel, or where a factor in one of the terms
    overflows or underflows."""
    # --- act --------------------------
    result = function(order, DoubleDouble(x, 0.0))

    # --- assert -----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        assert abs(to_mpmath(result) / mpmath_function(order, x) - 1) <= 1e-16


@pytest.mark.parametrize(
    "function, order, x, expected",
    [
        (dd_parabolic_cylinder_d, 0.0, 0.0, 1.0),
        (dd_parabolic_cylinder_d, 1.0, 0.0, 0.0),
        (dd_parabolic_cylinder_d, 1.0, 2.0**-600, 2.0**-600),
        (dd_parabolic_cylinder_d, 3.0, 2.0, 2.0 * math.exp(-1.0)),  # x^3 - 3*x = 2
        (dd_parabolic_cylinder_d, 40.0, 2.0**41, 0.0),
        (dd_parabolic_cylinder_d, 3.0, -(2.0**41), 0.0),
        (dd_parabolic_cylinder_d, 0.5, -60.0, math.nan),
        (dd_parabolic_cylinder_v, 1.5, 0.0, 0.0),
        (dd_parabolic_cylinder_v, 0.5, 2.0, math.sqrt(2.0 / math.pi) * math.exp(1.0)),
        (dd_parabolic_cylinder_v, 3.0, -(2.0**41), 0.0),
        (dd_parabolic_cylinder_v, 0.5, -60.0, math.nan),
        (dd_parabolic_cylinder_v, 0.5, 60.0, math.nan),
    ],
)
def test_functions_at_special_values(function, order, x, expected):
    """Each function is exact at 0, equals an elementary function at some orders, underflows to 0, and is NaN where it
    overflows."""
    assert function(order, DoubleDouble(x, 0.0)).hi == pytest.approx(expected, rel=1e-15, abs=0.0, nan_ok=True)
