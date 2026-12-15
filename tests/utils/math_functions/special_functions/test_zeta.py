import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import riemann_zeta, riemann_zeta_difference
from sunnbear._core.utils.math_functions.special_functions import zeta

_MPMATH_DIGITS = 60
# For a large r, where zeta is close to its limit 1, mpmath needs more digits: zeta(r + u) - zeta(r) is then about
# 2^-r*u.
_MPMATH_DIGITS_FOR_DIFFERENCES = 150
_N_RANDOM_ARGUMENTS = 300
# `riemann_zeta` calls the platform's `math.exp`, `math.log` and `math.pow`, whose errors differ between platforms; the
# bound leaves 2 ulps of margin above the 8 ulps that `riemann_zeta` documents.
_RIEMANN_ZETA_ULPS = 10.0


def _random_next_to_trivial_zeros(rng: random.Random) -> float:
    """Return a float next to a trivial zero from -2 to -250, at a random distance from 2^-50 to 1/2."""
    return -2.0 * rng.randint(1, 125) + rng.choice([-1.0, 1.0]) * rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(2, 50)


# Each entry draws random arguments from 1 range of `riemann_zeta`; the module docstring of `zeta` describes the ranges.
_ZETA_ARGUMENT_DRAWS = {
    "the reflection formula with Gamma's duplication formula, down to -259": lambda rng: rng.uniform(-259.0, -171.0),
    "the reflection formula, down to -170": lambda rng: rng.uniform(-170.0, -2.0),
    "the reflection formula, on (-2, 0)": lambda rng: rng.uniform(-2.0, -1e-8),
    "the reflection formula, next to the trivial zeros": _random_next_to_trivial_zeros,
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


def _random_difference_arguments(
    rng: random.Random, r_low: float, r_high: float, log2_largest_relative_offset: float
) -> list[tuple[float, float]]:
    """Return pairs ``(u, r)`` with ``r`` drawn from ``[r_low, r_high]``, and ``|u|`` from 2^-60 to
    2^`log2_largest_relative_offset` times ``|r|``.

    The pairs leave out an ``r + u`` below -2, or on the other side of the pole than ``r``.
    """
    pairs = []
    while len(pairs) < _N_RANDOM_ARGUMENTS:
        r = rng.uniform(r_low, r_high)
        u = rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-60.0, log2_largest_relative_offset) * max(abs(r), 0.1)
        if r + u > -2.0 and (r - 1.0) * (r + u - 1.0) > 0.0:
            pairs.append((u, r))
    return pairs


@pytest.mark.parametrize(
    "r_low, r_high, log2_largest_relative_offset, relative_error_bound",
    [
        (-2.0, -1.0, 0.0, 1e-10),
        (-1.0, 0.0, 0.0, 1e-12),
        (0.0, 0.99, 0.0, 1e-14),
        (1.001, 1.1, 8.0, 1e-14),
        (1.01, 2.0, 0.0, 1e-15),
        (2.0, 10.0, 0.0, 1e-15),
        (10.0, 120.0, 0.0, 1e-14),
    ],
)
def test_riemann_zeta_difference_keeps_its_relative_accuracy_above_minus_2(
    r_low, r_high, log2_largest_relative_offset, relative_error_bound
):
    """Above -2, `riemann_zeta_difference` is within the bound of mpmath's ``zeta(r + u) - zeta(r)``, relatively, also
    where ``u`` is many orders of magnitude below ``r`` and on the near-flat approach to 1.

    The bound grows toward -2, where the terms of the Euler-Maclaurin sum cancel by up to a factor of about 500.
    """
    # --- arrange ----------------------
    arguments = _random_difference_arguments(random.Random(r_low), r_low, r_high, log2_largest_relative_offset)

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for u, r in arguments:
            exact = mpmath.zeta(mpmath.mpf(r) + mpmath.mpf(u)) - mpmath.zeta(r)
            error = abs(mpmath.mpf(riemann_zeta_difference(u, r)) - exact)
            assert error <= relative_error_bound * abs(exact), (u, r)


@pytest.mark.parametrize("k", [1, 2, 5, 17, 64, 125])
def test_riemann_zeta_difference_keeps_its_relative_accuracy_at_a_trivial_zero(k):
    """At a trivial zero ``r = -2k``, `riemann_zeta_difference` is ``zeta(r + u)`` within `_RIEMANN_ZETA_ULPS`, also
    where ``|u|`` is far below the spacing of the float64 values next to ``r``."""
    # --- arrange ----------------------
    r = -2.0 * k
    offsets = [side * 2.0**-j for side in (-1.0, 1.0) for j in (1, 10, 30, 52, 60, 80)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for u in offsets:
            exact = mpmath.zeta(mpmath.mpf(r) + mpmath.mpf(u))
            error_bound = _RIEMANN_ZETA_ULPS * math.ulp(float(exact))
            assert abs(mpmath.mpf(riemann_zeta_difference(u, r)) - exact) <= error_bound, u


@pytest.mark.parametrize(
    "u, r, expected",
    [
        (0.5, 0.5, math.inf),  # r + u is the pole
        (-0.5, 1.5, math.inf),
        (0.5, 1.0, math.inf),  # r is the pole, where zeta(r) is infinite
        (math.nan, 0.5, math.nan),
        (0.5, math.nan, math.nan),
        (0.0, 3.0, 0.0),
    ],
)
def test_riemann_zeta_difference_at_the_pole_and_special_values(u, r, expected):
    """`riemann_zeta_difference` is infinite where ``r`` or ``r + u`` is the pole, NaN for NaN, and 0 for ``u = 0``."""
    assert abs(riemann_zeta_difference(u, r)) == pytest.approx(expected, abs=0.0, nan_ok=True)


def test_two_pi_relative_error_is_the_mpmath_value():
    """`_TWO_PI_RELATIVE_ERROR` is the relative rounding error of `math.tau`, within 1e-3 of it."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        exact = float((mpmath.mpf(math.tau) - 2 * mpmath.pi) / (2 * mpmath.pi))

    # --- act --------------------------
    relative_error = zeta._TWO_PI_RELATIVE_ERROR

    # --- assert -----------------------
    assert relative_error == pytest.approx(exact, rel=1e-3)
