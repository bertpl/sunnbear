"""The exponential integral ``E_n`` and the difference of 2 of its values agree with mpmath."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import exponential_integral_e_n, exponential_integral_e_n_difference

# mpmath loses digits of E_n at a high order, so the tests use many more digits than the results have.
_MPMATH_DIGITS = 100
_N_RANDOM_ARGUMENTS = 40
_ORDERS = [1, 2, 3, 8, 11, 32]
# `exponential_integral_e_n` calls functions of the platform's math library, whose errors differ between platforms; the
# bound leaves 2 ulps of margin above the documented 8 ulps.
_EXPONENTIAL_INTEGRAL_E_N_ULPS = 10.0


# Each entry draws random arguments from 1 range of `exponential_integral_e_n`.
_ARGUMENT_DRAWS = {
    "next to 0": lambda rng: rng.uniform(1.0, 2.0) * 2.0 ** -rng.randint(2, 60),
    "around the borders of the power series": lambda rng: rng.uniform(0.3, 1.1),
    "on the decay": lambda rng: rng.uniform(1.0, 60.0),
    "on the tail": lambda rng: rng.uniform(60.0, 690.0),
}


@pytest.mark.parametrize("draw_name", list(_ARGUMENT_DRAWS))
@pytest.mark.parametrize("n", [0, *_ORDERS])
def test_exponential_integral_e_n_agrees_with_mpmath(n, draw_name):
    """`exponential_integral_e_n` is within `_EXPONENTIAL_INTEGRAL_E_N_ULPS` of mpmath's value over each range."""
    # --- arrange ----------------------
    rng = random.Random(draw_name)
    arguments = [_ARGUMENT_DRAWS[draw_name](rng) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath.expint(n, x)
            error = abs(mpmath.mpf(exponential_integral_e_n(n, x)) - exact)
            assert error <= _EXPONENTIAL_INTEGRAL_E_N_ULPS * math.ulp(float(exact)), x


@pytest.mark.parametrize(
    "n, x, expected",
    [
        (0, 0.0, math.inf),
        (1, 0.0, math.inf),
        (2, 0.0, 1.0),
        (32, 0.0, 1.0 / 31.0),
        (0, 800.0, 0.0),
        (1, 800.0, 0.0),
        (2, math.inf, 0.0),
        (2, -0.5, math.nan),
        (2, math.nan, math.nan),
    ],
)
def test_exponential_integral_e_n_at_0_and_special_values(n, x, expected):
    """`exponential_integral_e_n` returns the expected value at 0, where it underflows, and outside its domain."""
    assert exponential_integral_e_n(n, x) == pytest.approx(expected, rel=1e-15, abs=0.0, nan_ok=True)


@pytest.mark.parametrize(
    "r_low, r_high",
    [
        pytest.param(1e-9, 1e-3, id="next_to_0"),
        pytest.param(1e-3, 0.8, id="power_series"),
        pytest.param(0.8, 1.2, id="around_the_border_at_1"),
        pytest.param(1.2, 300.0, id="taylor_series"),
        pytest.param(300.0, 690.0, id="far_down_the_tail"),
    ],
)
@pytest.mark.parametrize("n", _ORDERS)
def test_exponential_integral_e_n_difference_keeps_its_relative_accuracy(n, r_low, r_high):
    """`exponential_integral_e_n_difference` agrees with mpmath, also where ``y - r`` is far smaller than ``r``."""
    # --- arrange ----------------------
    rng = random.Random(r_low)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        r = rng.uniform(r_low, r_high)
        arguments.append((rng.choice([-0.99, 0.99]) * 2.0 ** rng.uniform(-50.0, 0.0) * r, r))
        arguments.append((rng.uniform(-r, 3.0 * r), r))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for offset, r in arguments:
            y = r + offset
            exact = mpmath.expint(n, mpmath.mpf(r) + mpmath.mpf(offset)) - mpmath.expint(n, r)
            # the slope of E_n is -E_(n - 1)
            rounding_effect = mpmath.expint(n - 1, y) * math.ulp(y)
            error = abs(mpmath.mpf(exponential_integral_e_n_difference(n, y, offset, r)) - exact)
            # far down the tail, the difference can be subnormal, with a rounding error of up to 1 subnormal step
            assert error <= 1e-14 * abs(exact) + rounding_effect + math.ulp(0.0), (offset, r)


@pytest.mark.parametrize("r", [1e-6, 0.5, 2.0, 50.0])
@pytest.mark.parametrize("n", [2, 3, 32])
def test_exponential_integral_e_n_difference_at_y_0(n, r):
    """From order 2 on, `exponential_integral_e_n_difference` at ``y = 0`` is ``1/(n - 1) - E_n(r)``."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        expected = float(mpmath.mpf(1) / (n - 1) - mpmath.expint(n, r))

    # --- act / assert -----------------
    assert exponential_integral_e_n_difference(n, 0.0, -r, r) == pytest.approx(expected, rel=1e-14)


@pytest.mark.parametrize(
    "n, y, offset, r, expected",
    [
        (1, 0.5, 0.0, 0.5, 0.0),
        (2, 2.0, 0.0, 2.0, 0.0),
        (1, 0.0, -0.5, 0.5, math.inf),
        (1, 0.0, -2.0, 2.0, math.inf),
        (2, -0.5, -1.0, 0.5, math.nan),
        (2, math.nan, math.nan, 0.5, math.nan),
    ],
)
def test_exponential_integral_e_n_difference_at_special_values(n, y, offset, r, expected):
    """`exponential_integral_e_n_difference` returns the expected value where it is 0, infinite or NaN."""
    assert exponential_integral_e_n_difference(n, y, offset, r) == pytest.approx(expected, abs=0.0, nan_ok=True)
