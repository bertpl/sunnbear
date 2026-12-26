import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import gamma_function, gamma_function_difference
from sunnbear._core.utils.math_functions.special_functions.gamma import barnes_g_function, gamma_and_digamma

_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 300
# `gamma_function` calls the platform's `math.exp` once, whose error differs between platforms; the bound leaves 1 ulp
# of margin above the 2 ulps that `gamma_function` documents.
_GAMMA_FUNCTION_ULPS = 3.0


def _random_next_to_poles(rng: random.Random) -> float:
    """Return a float next to a pole from 0 to -19, at a random distance from 2^-45 to 1/4."""
    k = rng.randint(-19, 0)
    if k == 0:
        side = 1.0
    else:
        side = rng.choice([-1.0, 1.0])
    return k + side * rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(3, 45)


# Each entry draws random arguments from 1 range of `gamma_function`; the docstring of the module `gamma_and_digamma`
# describes the ranges from 10 on, between -20 and 10, and up to -20.
_GAMMA_ARGUMENT_DRAWS = {
    "Stirling's series, from 10 to the overflow": lambda rng: rng.uniform(10.0, 171.62),
    "the product, on (0, 10)": lambda rng: rng.uniform(0.0, 10.0),
    "the product, next to 0": lambda rng: rng.uniform(1.0, 2.0) * 2.0 ** rng.randint(-60, -2),
    "the product, on (-20, 0)": lambda rng: rng.uniform(-20.0, 0.0),
    "the product, next to the poles": _random_next_to_poles,
    "the reflection formula, down to -180": lambda rng: rng.uniform(-180.0, -20.0),
}


@pytest.mark.parametrize("draw_name", list(_GAMMA_ARGUMENT_DRAWS))
def test_gamma_function_agrees_with_mpmath(draw_name):
    """`gamma_function` is within `_GAMMA_FUNCTION_ULPS` of mpmath's value over each range, also next to the poles."""
    # --- arrange ----------------------
    rng = random.Random(draw_name)
    arguments = [_GAMMA_ARGUMENT_DRAWS[draw_name](rng) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath.gamma(x)
            assert abs(mpmath.mpf(gamma_function(x)) - exact) <= _GAMMA_FUNCTION_ULPS * math.ulp(float(exact)), x


@pytest.mark.parametrize(
    "x, expected",
    [
        (0.0, math.nan),
        (-1.0, math.nan),
        (-20.0, math.nan),
        (-200.0, math.nan),
        (-math.inf, math.nan),
        (math.nan, math.nan),
        (171.7, math.inf),
        (math.inf, math.inf),
        (-190.5, 0.0),  # Gamma(-190.5) is about 1e-350, below the smallest subnormal float64
    ],
)
def test_gamma_function_at_its_poles_and_special_values(x, expected):
    """`gamma_function` is NaN at its poles, at minus infinity and for NaN, infinite where it overflows, and 0 where it
    underflows."""
    assert gamma_function(x) == pytest.approx(expected, abs=0.0, nan_ok=True)


def _extremum_locations() -> list[mpmath.mpf]:
    """Return the gamma function's minimum on ``x > 0`` and its extrema between the poles 0 and -20, from mpmath."""
    with mpmath.workdps(_MPMATH_DIGITS):
        minimum = mpmath.findroot(mpmath.digamma, 1.46)
        between_poles = [
            mpmath.findroot(mpmath.digamma, (-k + 1e-9, -k + 1 - 1e-9), solver="anderson") for k in range(1, 21)
        ]
    return [minimum, *between_poles]


@pytest.mark.parametrize("extremum", _extremum_locations(), ids=lambda extremum: f"{float(extremum):.4f}")
def test_gamma_function_difference_keeps_its_accuracy_next_to_an_extremum(extremum):
    """Next to each extremum of the gamma function, `gamma_function_difference` is within 1 ulp plus 1e-22 times
    ``Gamma(r)`` of mpmath's ``Gamma(r + u) - Gamma(r)``.

    The arguments put the difference many orders of magnitude below ``Gamma(r)``; computed as the difference of 2
    float64 values of ``Gamma``, it would be rounding noise there.
    """
    # --- arrange ----------------------
    roots = [float(extremum) + side * 2.0**-k for side in (-1.0, 1.0) for k in (1, 10, 20, 30)]
    arguments = [(side * abs(r) * 2.0**-k, r) for r in roots for side in (-1.0, 1.0) for k in (10, 30, 50)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for u, r in arguments:
            exact = mpmath.gamma(mpmath.mpf(r) + mpmath.mpf(u)) - mpmath.gamma(r)
            error_bound = math.ulp(float(exact)) + 1e-22 * abs(float(mpmath.gamma(r)))
            assert abs(mpmath.mpf(gamma_function_difference(u, r)) - exact) <= error_bound, (u, r)


@pytest.mark.parametrize(
    "u, r",
    [(-1.5, 0.5), (0.5, -2.0), (math.nan, 0.5), (0.5, -math.inf), (1.0, 171.0), (0.5, 172.0)],
)
def test_gamma_function_difference_at_a_pole_or_overflow(u, r):
    """`gamma_function_difference` is NaN where ``r`` or ``r + u`` is a pole, minus infinity or NaN, or above 171.62,
    where the gamma function overflows."""
    assert math.isnan(gamma_function_difference(u, r))


@pytest.mark.parametrize(
    "constant, compute_mpmath_value",
    [
        (gamma_and_digamma._HALF_LN_TWO_PI, lambda: mpmath.log(2 * mpmath.pi) / 2),
        (gamma_and_digamma._LN_PI, lambda: mpmath.log(mpmath.pi)),
        (barnes_g_function._LN_GLAISHER, lambda: mpmath.log(mpmath.glaisher)),
        (barnes_g_function._ONE_TWELFTH, lambda: mpmath.mpf(1) / 12),
    ],
)
def test_double_double_constants_are_mpmath_values(constant, compute_mpmath_value):
    """Each double-double constant of the package is normalized, and within 2^-106 of mpmath's value, relatively."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        exact = compute_mpmath_value()

        # --- act ----------------------
        error = abs(mpmath.mpf(constant.hi) + mpmath.mpf(constant.lo) - exact) / exact

    # --- assert -----------------------
    assert constant.hi + constant.lo == constant.hi
    assert error <= 2.0**-106


def test_approximate_digamma_agrees_with_mpmath():
    """`approximate_digamma` is within 1e-9 times ``max(|psi(y)|, 1)`` of mpmath's digamma function, from 2^-10 to
    2^10, also next to its zero at 1.46."""
    # --- arrange ----------------------
    rng = random.Random(0)
    arguments = [2.0 ** rng.uniform(-10.0, 10.0) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for y in arguments:
            exact = mpmath.digamma(y)
            assert abs(mpmath.mpf(gamma_and_digamma.approximate_digamma(y)) - exact) <= 1e-9 * max(abs(exact), 1), y
