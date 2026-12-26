"""The package's functions of a double-double agree with mpmath, also next to their poles and zeros."""

import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import two_sum
from sunnbear._core.utils.math_functions.special_functions.gamma import (
    dd_barnes_g_function,
    dd_digamma,
    dd_gamma_function,
    dd_hadamards_gamma_function,
    dd_log_abs_gamma,
    dd_reciprocal_gamma,
)
from tests.utils.double_double.helpers import to_mpmath
from tests.utils.math_functions.special_functions.gamma.mpmath_hadamards_gamma_function import (
    mpmath_hadamards_gamma_function,
)

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 60


# Each entry holds a function, its mpmath reference, the bounds of its absolute and its relative error, and ranges of x:
# 1 range per way in which the function computes its value.
_FUNCTIONS = [
    pytest.param(dd_gamma_function, mpmath.gamma, 0.0, 1e-23, [(-150, -20), (-20, 10), (10, 171)], id="gamma"),
    pytest.param(
        dd_log_abs_gamma,
        lambda x: mpmath.re(mpmath.loggamma(x)),
        1e-23,
        1e-30,
        [(-1e3, -20), (-20, 10), (10, 1e9)],
        id="log_abs_gamma",
    ),
    pytest.param(
        dd_reciprocal_gamma, mpmath.rgamma, 0.0, 1e-23, [(-170, -20), (-20, 10), (10, 160)], id="reciprocal_gamma"
    ),
    pytest.param(dd_digamma, mpmath.digamma, 1e-23, 1e-30, [(-100, -20), (-20, 10), (10, 1e9)], id="digamma"),
    pytest.param(dd_barnes_g_function, mpmath.barnesg, 0.0, 1e-21, [(-24, 10), (10, 28)], id="barnes_g"),
    pytest.param(
        dd_hadamards_gamma_function,
        mpmath_hadamards_gamma_function,
        0.0,
        1e-21,
        [(-150, -20), (-20, 0.5), (0.5, 171)],
        id="hadamards_gamma",
    ),
]


@pytest.mark.parametrize("function, mpmath_function, absolute_error_bound, relative_error_bound, ranges", _FUNCTIONS)
def test_function_of_a_double_double_agrees_with_mpmath(
    function, mpmath_function, absolute_error_bound, relative_error_bound, ranges
):
    """Each function differs from mpmath by at most the sum of its absolute and relative error bounds, at random
    double-doubles in each range, and at distances from 2^-45 to 1/8 from the integers in it."""
    # --- arrange ----------------------
    rng = random.Random(0)
    arguments = []
    for lower, upper in ranges:
        for _ in range(_N_RANDOM_ARGUMENTS):
            x = rng.uniform(lower, upper)
            arguments.append(two_sum(x, 2.0**-55 * rng.uniform(-1.0, 1.0) * x))
            integer = float(rng.randint(int(lower) + 1, int(upper) - 1))
            arguments.append(two_sum(integer, rng.choice([-1.0, 1.0]) * 2.0 ** -rng.randint(3, 45)))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            value = function(x)
            exact = mpmath_function(to_mpmath(x))
            error = abs(to_mpmath(value) - exact)
            assert error <= absolute_error_bound + relative_error_bound * abs(exact), x


@pytest.mark.parametrize(
    "function, x",
    [
        *[pytest.param(dd_reciprocal_gamma, x, id=f"reciprocal_gamma_at_{x:.0f}") for x in (0.0, -1.0, -19.0, -20.0)],
        *[pytest.param(dd_barnes_g_function, x, id=f"barnes_g_at_{x:.0f}") for x in (0.0, -1.0, -23.0)],
    ],
)
def test_function_is_zero_at_its_zeros(function, x):
    """``1/Gamma`` and the Barnes G function are exactly 0 at 0 and at the negative integers."""
    assert function(two_sum(x, 0.0)).hi == 0.0
