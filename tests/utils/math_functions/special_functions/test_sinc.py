import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import sinc, sinc_difference

# mpmath computes the reference values with this many decimal digits, about 200 bits.
_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 300


def _error_in_ulps(value: float, exact: mpmath.mpf) -> float:
    """Return the distance from `value` to `exact` in ulps of `exact` rounded to float64."""
    return float(abs(mpmath.mpf(value) - exact) / math.ulp(float(exact)))


def _mpmath_sinc(x: float | mpmath.mpf) -> mpmath.mpf:
    """Return ``sin(pi*x)/(pi*x)`` in mpmath, with its limit 1 at 0."""
    if x == 0:
        return mpmath.mpf(1)
    else:
        return mpmath.sinpi(x) / (mpmath.pi * x)


def _random_next_to_integers(rng: random.Random) -> float:
    """Return a float next to an integer from 1 to 1000, at a random distance from 2^-40 to 1/4 relative to 1."""
    k = rng.randint(1, 1000)
    return k + rng.choice([-1.0, 1.0]) * rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(2, 40)


# Each entry draws random arguments from 1 range of `sinc`.
_SINC_ARGUMENT_DRAWS = {
    "up to 100": lambda rng: rng.uniform(-100.0, 100.0),
    "next to its zeros": _random_next_to_integers,
    "up to 2^52": lambda rng: rng.uniform(1.0, 2.0) * 2.0 ** rng.randint(7, 51),
    "next to 0": lambda rng: rng.uniform(1.0, 2.0) * 2.0 ** rng.randint(-30, -1),
}


@pytest.mark.parametrize("draw_name", list(_SINC_ARGUMENT_DRAWS))
def test_sinc_agrees_with_mpmath_within_1_ulp(draw_name):
    """`sinc` is within 1 ulp of mpmath's value over each range, also next to its zeros at the integers."""
    # --- arrange ----------------------
    rng = random.Random(draw_name)
    arguments = [_SINC_ARGUMENT_DRAWS[draw_name](rng) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            assert _error_in_ulps(sinc(x), _mpmath_sinc(x)) <= 1.0, x


@pytest.mark.parametrize(
    "x, expected",
    [
        (0.0, 1.0),
        (2.0**-31, 1.0),
        (3.0, 0.0),
        (-3.0, 0.0),
        (2.0**52, 0.0),
        (2.0**60 + 2.0**10, 0.0),
        (math.inf, 0.0),
        (-math.inf, 0.0),
        (math.nan, math.nan),
    ],
)
def test_sinc_at_its_limits_zeros_and_special_values(x, expected):
    """`sinc` is 1 next to 0, exactly 0 at each integer, 0 at infinity and NaN for NaN."""
    assert sinc(x) == pytest.approx(expected, abs=0.0, nan_ok=True)


# Each entry pairs roots ``r`` with offsets ``u`` from 2^-10 to 2^-50 of ``|r|``: next to the maximum at 0, where the 2
# values of sinc agree to about pi^2*r*u/3, and next to the zeros, where sinc(r) is small.
_SINC_DIFFERENCE_ARGUMENTS = {
    "next to the maximum": [
        (side_r * 2.0**-k, side_u * 2.0**-k * 2.0**-j)
        for side_r in (-1.0, 1.0)
        for k in (1, 5, 10, 20, 30)
        for side_u in (-1.0, 1.0)
        for j in (10, 30, 50)
    ],
    "next to the zeros": [
        (n + side_r * 2.0**-k, side_u * n * 2.0**-j)
        for n in (1.0, 2.0, 17.0, 1000.0)
        for side_r in (-1.0, 1.0)
        for k in (2, 20, 40)
        for side_u in (-1.0, 1.0)
        for j in (10, 30, 50)
    ],
}


@pytest.mark.parametrize("arguments_name", list(_SINC_DIFFERENCE_ARGUMENTS))
def test_sinc_difference_keeps_its_accuracy_where_its_2_values_nearly_cancel(arguments_name):
    """`sinc_difference` is within 1 ulp plus 2^-100 times ``|sinc(r)|`` of mpmath's ``sinc(r + u) - sinc(r)``, also
    where the difference is many orders of magnitude below ``sinc(r)``."""
    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for r, u in _SINC_DIFFERENCE_ARGUMENTS[arguments_name]:
            exact = _mpmath_sinc(mpmath.mpf(r) + mpmath.mpf(u)) - _mpmath_sinc(mpmath.mpf(r))
            error_bound = math.ulp(float(exact)) + 2.0**-100 * abs(float(_mpmath_sinc(mpmath.mpf(r))))
            assert abs(mpmath.mpf(sinc_difference(u, r)) - exact) <= error_bound, (r, u)


@pytest.mark.parametrize("u, r", [(0.5, 0.0), (-0.5, 0.0), (1.0, 2.0), (0.0, 0.25)])
def test_sinc_difference_at_its_limit_and_zeros(u, r):
    """`sinc_difference` uses the limit 1 at 0, is exact at the zeros, and is 0 for ``u = 0``."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        expected = float(_mpmath_sinc(mpmath.mpf(r) + mpmath.mpf(u)) - _mpmath_sinc(mpmath.mpf(r)))

    # --- act / assert -----------------
    assert sinc_difference(u, r) == expected
