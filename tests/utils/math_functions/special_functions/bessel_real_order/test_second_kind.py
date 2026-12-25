"""`bessel_yv` and `bessel_yv_zero` agree with mpmath, also next to the zeros of ``Y_nu``."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import bessel_yv, bessel_yv_zero
from sunnbear._core.utils.math_functions.special_functions.bessel_real_order.hankel_expansion import hankel_min_x

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 150
# `bessel_yv` calls functions of the platform's math library, such as `math.pow` and `math.sinh`, whose errors differ
# between platforms; the bound leaves 4 ulps of margin above the 8 ulps that `bessel_yv` documents.
_BESSEL_YV_ULPS = 12.0
_LARGEST_ORDER = 20.0


# Each entry draws a random argument for the order nu from 1 regime of `bessel_yv`; the docstring of the module
# `second_kind` describes the regimes.
_REGIME_DRAWS = {
    "Temme's series": lambda rng, nu: 2.0 ** rng.uniform(-30.0, math.log2(0.75)),
    "Steed's method": lambda rng, nu: rng.uniform(0.75, hankel_min_x(nu)),
    "Hankel's expansion": lambda rng, nu: hankel_min_x(nu) * 2.0 ** rng.uniform(0.0, 32.0),
}


@pytest.mark.parametrize("regime", list(_REGIME_DRAWS))
def test_bessel_yv_agrees_with_mpmath(regime):
    """`bessel_yv` is within `_BESSEL_YV_ULPS` of mpmath's value in each regime, for orders from 0 to 20."""
    # --- arrange ----------------------
    rng = random.Random(regime)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        nu = rng.choice([float(rng.randint(0, 20)), rng.randint(0, 40) / 2.0, rng.uniform(0.0, _LARGEST_ORDER)])
        arguments.append((nu, _REGIME_DRAWS[regime](rng, nu)))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for nu, x in arguments:
            exact = mpmath.bessely(nu, x)
            assert abs(mpmath.mpf(bessel_yv(nu, x)) - exact) <= _BESSEL_YV_ULPS * math.ulp(float(exact)), (nu, x)


# The zeros cover both regimes that hold zeros: Steed's method, and Hankel's expansion for the higher zeros.
_ORDERS_AND_ZERO_INDICES = [(0.0, 1), (0.0, 12), (0.25, 2), (0.5, 30), (2.5, 1), (7.2, 4), (20.0, 1), (20.0, 55)]


@pytest.mark.parametrize("nu, m", _ORDERS_AND_ZERO_INDICES)
def test_bessel_yv_keeps_its_relative_accuracy_next_to_its_zeros(nu, m):
    """`bessel_yv` is within `_BESSEL_YV_ULPS` of mpmath's value at a relative distance from 2^-40 to 2^-10 of a zero,
    and has mpmath's sign at the floats directly next to the zero."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        zero = float(mpmath.besselyzero(nu, m))
    near_arguments = [zero * (1.0 + sign * 2.0**-k) for k in range(10, 41, 3) for sign in (-1.0, 1.0)]
    adjacent_arguments = [zero + i * math.ulp(zero) for i in range(-3, 4)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in near_arguments:
            exact = mpmath.bessely(nu, x)
            assert abs(mpmath.mpf(bessel_yv(nu, x)) - exact) <= _BESSEL_YV_ULPS * math.ulp(float(exact)), x
        for x in adjacent_arguments:
            assert (bessel_yv(nu, x) > 0.0) == (mpmath.bessely(nu, x) > 0), x


@pytest.mark.parametrize(
    "nu, x, expected",
    [
        (0.0, 0.0, -math.inf),
        (20.0, 1e-30, -math.inf),  # Y_20 overflows there
        (0.0, -1.0, math.nan),
        (3.0, 1.1e12, math.nan),
        (-1.0, 1.0, math.nan),
        (20.5, 1.0, math.nan),
        (math.nan, 1.0, math.nan),
        (1.0, math.nan, math.nan),
    ],
)
def test_bessel_yv_at_special_values(nu, x, expected):
    """`bessel_yv` is minus infinity at 0 and where ``Y_nu`` overflows, and NaN below 0, outside the orders from 0 to
    20, above 1e12 and for NaN."""
    assert bessel_yv(nu, x) == pytest.approx(expected, nan_ok=True)


@pytest.mark.parametrize("nu", [0.0, 0.25, 0.5, 1.0, 2.5, 7.2, 13.5, 20.0])
def test_bessel_yv_zero_agrees_with_mpmath(nu):
    """`bessel_yv_zero` is within 2 ulps of mpmath's zeros, from the 1st to the 40th."""
    # --- act / assert -----------------
    with mpmath.workdps(40):
        for m in (1, 2, 3, 8, 40):
            exact = mpmath.besselyzero(nu, m)
            assert abs(mpmath.mpf(bessel_yv_zero(nu, float(m))) - exact) <= 2.0 * math.ulp(float(exact)), m


@pytest.mark.parametrize("nu", [0.0, 7.5, 20.0])
def test_bessel_yv_zero_agrees_with_mcmahons_expansion_at_a_very_large_index(nu):
    """At the index ``m = 2^31``, the zero is within 1e-15, relatively, of McMahon's expansion (DLMF 10.21.19), whose
    2nd correction term is below float64 accuracy there."""
    # --- arrange ----------------------
    m = 2.0**31
    with mpmath.workdps(40):
        beta = (m + mpmath.mpf(nu) / 2 - mpmath.mpf(3) / 4) * mpmath.pi
        expected = float(beta - (4 * mpmath.mpf(nu) ** 2 - 1) / (8 * beta))

    # --- act / assert -----------------
    assert bessel_yv_zero(nu, m) == pytest.approx(expected, rel=1e-15)


@pytest.mark.parametrize("nu, m", [(20.5, 1.0), (-1.0, 1.0), (0.0, 1e12)])
def test_bessel_yv_zero_is_nan_outside_its_range(nu, m):
    """`bessel_yv_zero` is NaN for an order outside the range from 0 to 20, and for a zero above 1e12."""
    assert math.isnan(bessel_yv_zero(nu, m))
