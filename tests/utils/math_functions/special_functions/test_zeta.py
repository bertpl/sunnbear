import math
import random

import mpmath
import pytest

from sunnbear._core.utils.double_double import two_sum
from sunnbear._core.utils.math_functions import riemann_zeta, riemann_zeta_of_double_double
from sunnbear._core.utils.math_functions.special_functions import zeta

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 300
# `riemann_zeta` calls functions of the platform's math library, such as `math.pow`, whose errors differ between
# platforms; the bound leaves 2 ulps of margin above the 8 ulps that `riemann_zeta` documents.
_RIEMANN_ZETA_ULPS = 10.0


# Each entry draws random arguments from 1 range of `riemann_zeta`; the module docstring of `zeta` describes the ranges.
_ZETA_ARGUMENT_DRAWS = {
    "the reflection formula with Gamma's duplication formula, down to -259": lambda rng: rng.uniform(-259.0, -171.0),
    "the reflection formula, down to -170": lambda rng: rng.uniform(-170.0, -2.0),
    "the reflection formula, on (-2, 0)": lambda rng: rng.uniform(-2.0, -1e-8),
    "the reflection formula, next to the trivial zeros": lambda rng: (
        -2.0 * rng.randint(1, 125) + rng.choice([-1.0, 1.0]) * rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(2, 50)
    ),
    "the Taylor polynomial next to 0": lambda rng: rng.uniform(-1e-8, 1e-8),
    "Boost's approximations, on (0, 2]": lambda rng: rng.uniform(1e-8, 2.0),
    "Boost's approximations, next to the pole": lambda rng: 1.0 + rng.choice([-1.0, 1.0]) * 2.0 ** -rng.randint(2, 52),
    "the Euler-Maclaurin sum, on (2, 10]": lambda rng: rng.uniform(2.0, 10.0),
    "the approximation and sums of zeta(x) - 1, from 10 on": lambda rng: rng.uniform(10.0, 200.0),
}


@pytest.mark.parametrize("draw_name", list(_ZETA_ARGUMENT_DRAWS))
def test_riemann_zeta_agrees_with_mpmath(draw_name):
    """`riemann_zeta` is within `_RIEMANN_ZETA_ULPS` of mpmath's value over each range, also next to the trivial zeros
    and the pole."""
    # --- arrange ----------------------
    rng = random.Random(draw_name)
    arguments = [_ZETA_ARGUMENT_DRAWS[draw_name](rng) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath.zeta(x)
            assert abs(mpmath.mpf(riemann_zeta(x)) - exact) <= _RIEMANN_ZETA_ULPS * math.ulp(float(exact)), x


@pytest.mark.parametrize(
    "x, expected",
    [
        (1.0, math.inf),
        (math.nan, math.nan),
        (0.0, -0.5),
        (-1.0, -1.0 / 12.0),
        (-2.0, 0.0),
        (-200.0, 0.0),
        (-261.5, -math.inf),  # zeta(-261.5) is about -7e310, beyond the largest float64
        (-263.5, math.inf),
        (-350.5, math.inf),  # below -339, zeta overflows even with Gamma's duplication formula
        (-352.5, -math.inf),
        (math.inf, 1.0),
    ],
)
def test_riemann_zeta_at_its_pole_zeros_and_special_values(x, expected):
    """`riemann_zeta` is infinite at its pole, exactly 0 at its trivial zeros, infinite where it overflows, and NaN for
    NaN."""
    assert riemann_zeta(x) == pytest.approx(expected, rel=1e-15, abs=0.0, nan_ok=True)


@pytest.mark.parametrize("k", [1, 2, 5, 17, 64, 125])
def test_riemann_zeta_of_double_double_keeps_its_relative_accuracy_next_to_a_trivial_zero(k):
    """With ``r = -2k`` a trivial zero, `riemann_zeta_of_double_double` is ``zeta(r + offset)`` within
    `_RIEMANN_ZETA_ULPS`, also where ``|offset|`` is far below the spacing of the float64 values next to ``r``."""
    # --- arrange ----------------------
    r = -2.0 * k
    offsets = [side * 2.0**-j for side in (-1.0, 1.0) for j in (1, 10, 30, 52, 60, 80)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for offset in offsets:
            exact = mpmath.zeta(mpmath.mpf(r) + mpmath.mpf(offset))
            error_bound = _RIEMANN_ZETA_ULPS * math.ulp(float(exact))
            assert abs(mpmath.mpf(riemann_zeta_of_double_double(two_sum(r, offset))) - exact) <= error_bound, offset


@pytest.mark.parametrize(
    "offset, r, expected",
    [
        (0.5, 0.5, math.inf),  # r + offset is the pole
        (0.0, -4.0, 0.0),  # r + offset is a trivial zero
        (math.nan, 0.5, math.nan),
        (0.5, math.nan, math.nan),
    ],
)
def test_riemann_zeta_of_double_double_at_the_pole_zeros_and_special_values(offset, r, expected):
    """`riemann_zeta_of_double_double` is infinite at the pole, exactly 0 at a trivial zero, and NaN for NaN."""
    assert riemann_zeta_of_double_double(two_sum(r, offset)) == pytest.approx(expected, abs=0.0, nan_ok=True)


def test_two_pi_relative_error_is_the_mpmath_value():
    """`_TWO_PI_RELATIVE_ERROR` is within a relative 1e-3 of the relative rounding error of `math.tau`."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        exact = float((mpmath.mpf(math.tau) - 2 * mpmath.pi) / (2 * mpmath.pi))

    # --- act --------------------------
    relative_error = zeta._TWO_PI_RELATIVE_ERROR

    # --- assert -----------------------
    assert relative_error == pytest.approx(exact, rel=1e-3)
