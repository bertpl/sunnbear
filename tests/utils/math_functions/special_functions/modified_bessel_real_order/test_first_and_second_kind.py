"""`bessel_iv` and `bessel_kv`, and the differences of 2 values of each, agree with mpmath."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import bessel_iv, bessel_iv_difference, bessel_kv, bessel_kv_difference

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 60
_DOCUMENTED_ULPS = 2.0
_LARGEST_ORDER = 100.0


def _draw_order(rng: random.Random) -> float:
    """Return a random integer, half-integer or other real order from 0 to 100, or an order close to an integer."""
    return rng.choice(
        [
            float(rng.randint(0, 100)),
            rng.randint(0, 99) + 0.5,
            rng.uniform(0.0, _LARGEST_ORDER),
            rng.randint(0, 99) + 2.0 ** rng.uniform(-40.0, -10.0),
        ]
    )


# Each entry holds the function, mpmath's function, and the range from which the arguments of 1 regime are drawn; the
# docstrings of the modules `first_kind` and `second_kind` describe the regimes. An upper bound of 700 keeps ``I_nu``
# finite and ``K_nu`` a normal float64.
_REGIMES = {
    "I, power series": (bessel_iv, mpmath.besseli, lambda nu: (2.0**-10, 30.0)),
    "I, Wronskian": (bessel_iv, mpmath.besseli, lambda nu: (30.0, min(700.0, max(31.0, 0.5 * nu * nu + 25.0)))),
    "I, Hankel's expansion": (
        bessel_iv,
        mpmath.besseli,
        lambda nu: (min(700.0, max(30.0, 0.5 * nu * nu + 25.0)), 700.0),
    ),
    "K, Temme's series": (bessel_kv, mpmath.besselk, lambda nu: (2.0**-10, 4.0)),
    "K, Steed's method": (bessel_kv, mpmath.besselk, lambda nu: (4.0, 700.0)),
}


@pytest.mark.parametrize("regime", list(_REGIMES))
def test_bessel_iv_and_bessel_kv_agree_with_mpmath(regime):
    """Each function is within 2 ulps of mpmath's value in each regime, for orders from 0 to 100, as documented."""
    # --- arrange ----------------------
    rng = random.Random(regime)
    function, mpmath_function, x_range = _REGIMES[regime]
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        nu = _draw_order(rng)
        lowest_x, highest_x = x_range(nu)
        arguments.append((nu, lowest_x * (highest_x / lowest_x) ** rng.random()))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for nu, x in arguments:
            exact = mpmath_function(nu, x)
            if 1e-290 < exact < 1e308:
                assert abs(mpmath.mpf(function(nu, x)) - exact) <= _DOCUMENTED_ULPS * math.ulp(float(exact)), (nu, x)


@pytest.mark.parametrize(
    "nu, x, expected_i, expected_k",
    [
        (0.0, 0.0, 1.0, math.inf),
        (2.5, 0.0, 0.0, math.inf),
        (100.0, 1e-10, 0.0, math.inf),  # I_100 underflows and K_100 overflows
        (0.5, 2.0**-1030, 2.0**-515 * math.sqrt(2.0 / math.pi), 2.0**515 * math.sqrt(0.5 * math.pi)),
        (100.0, 750.0, math.inf, 0.0),
        (0.0, 1e300, math.inf, 0.0),
        (100.0, math.inf, math.inf, 0.0),
        (0.0, -1.0, math.nan, math.nan),
        (-1.0, 1.0, math.nan, math.nan),
        (100.5, 1.0, math.nan, math.nan),
        (math.nan, 1.0, math.nan, math.nan),
        (1.0, math.nan, math.nan, math.nan),
    ],
)
def test_bessel_iv_and_bessel_kv_at_special_values(nu, x, expected_i, expected_k):
    """Each function has its limit at 0, where it overflows or underflows and at infinity, and is NaN for a negative
    argument, outside the orders from 0 to 100 and for NaN."""
    assert bessel_iv(nu, x) == pytest.approx(expected_i, rel=1e-14, abs=0.0, nan_ok=True)
    assert bessel_kv(nu, x) == pytest.approx(expected_k, rel=1e-14, abs=0.0, nan_ok=True)


@pytest.mark.parametrize("nu, expected", [(0.0, 1.0), (1.0, 0.0)])
def test_bessel_iv_at_the_smallest_float(nu, expected):
    """`bessel_iv` has its limit at 0 also at the smallest float above 0, half of which rounds to 0."""
    assert bessel_iv(nu, math.ulp(0.0)) == expected


@pytest.mark.parametrize(
    "difference, mpmath_function", [(bessel_iv_difference, mpmath.besseli), (bessel_kv_difference, mpmath.besselk)]
)
@pytest.mark.parametrize("nu", [0.0, 0.3, 1.0, 7.5, 50.0, 100.0])
@pytest.mark.parametrize("r", [0.5, 6.0, 90.0])
def test_differences_keep_their_relative_accuracy(difference, mpmath_function, nu, r):
    """Each difference is within 1e-14 of mpmath's ``F(y) - F(r)``, relatively, from the floats next to ``r`` to far
    away from it, on both sides.

    ``u = y - r`` has no rounding error at any of the values of ``y``, which lie on both sides of the limits of the
    Taylor series.
    """
    # --- arrange ----------------------
    y_values = [math.nextafter(r, 0.0), math.nextafter(r, math.inf)]
    y_values += [r * (1.0 + sign * 2.0**-k) for k in (1, 2, 3, 6, 7, 20, 40) for sign in (-1.0, 1.0)]
    y_values += [r * 0.125, r * 3.0]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        exact_value_at_r = mpmath_function(nu, mpmath.mpf(r))
        for y in y_values:
            exact = mpmath_function(nu, mpmath.mpf(y)) - exact_value_at_r
            error = abs(mpmath.mpf(difference(nu, y, y - r, r)) - exact)
            assert error <= 1e-14 * abs(exact), y


@pytest.mark.parametrize("difference", [bessel_iv_difference, bessel_kv_difference])
def test_differences_are_0_at_equal_arguments(difference):
    """Each difference is exactly 0 at ``y = r``."""
    assert difference(2.5, 3.0, 0.0, 3.0) == 0.0


@pytest.mark.parametrize("difference", [bessel_iv_difference, bessel_kv_difference])
@pytest.mark.parametrize(
    "nu, y, r",
    [
        (1.0, 0.5, 0.0),
        (1.0, 0.5, -1.0),
        (1.0, -0.5, 1.0),
        (-1.0, 0.5, 1.0),
        (100.5, 0.5, 1.0),
        (math.nan, 0.5, 1.0),
        (1.0, math.nan, 1.0),
        (1.0, 0.5, math.nan),
    ],
)
def test_differences_are_nan_outside_their_domain(difference, nu, y, r):
    """Each difference is NaN where ``r`` is not positive, for a negative ``y``, outside the orders from 0 to 100 and
    for NaN."""
    assert math.isnan(difference(nu, y, y - r, r))
