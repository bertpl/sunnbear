import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import annuity_value

# Computing the formula directly loses about as many digits as the rate has zeros after its decimal point, and the rates
# go down to 1e-300.
_MPMATH_DIGITS = 350
_N_RANDOM_ARGUMENTS = 200
# `annuity_value` calls `expm1` and `log1p`, whose errors differ between platforms; the bound leaves 2 ulps of margin
# above the documented 3 ulps.
_MAX_ERROR_IN_ULPS = 5.0


@pytest.mark.parametrize("log10_rate_low, log10_rate_high", [(-300.0, -20.0), (-20.0, -4.0), (-4.0, 0.0), (0.0, 10.0)])
def test_annuity_value_agrees_with_mpmath(log10_rate_low, log10_rate_high):
    """`annuity_value` is within a few ulps of mpmath's value on each range of the rate, also extremely close to 0, for
    a number of payments up to 1024."""
    # --- arrange ----------------------
    rng = random.Random(log10_rate_low)
    arguments = [
        (10.0 ** rng.uniform(log10_rate_low, log10_rate_high), 2.0 ** rng.uniform(0.0, 10.0))
        for _ in range(_N_RANDOM_ARGUMENTS)
    ]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for rate, n in arguments:
            exact = (1 - (1 + mpmath.mpf(rate)) ** (-mpmath.mpf(n))) / mpmath.mpf(rate)
            error = abs(mpmath.mpf(annuity_value(rate, n)) - exact)
            assert error <= _MAX_ERROR_IN_ULPS * math.ulp(float(exact)), (rate, n)


@pytest.mark.parametrize(
    "rate, n, expected",
    [
        (0.0, 12.0, 12.0),  # without interest, the sum of the payments
        (1.0, 2.0, 0.75),
        (-0.5, 2.0, 6.0),  # a negative rate: 1/(1/2) + 1/(1/2)^2
        (3.0, 0.5, 1.0 / 6.0),
    ],
)
def test_annuity_value_at_simple_arguments(rate, n, expected):
    """`annuity_value` is ``n`` at a rate of 0, and also takes a negative rate and an ``n`` that is not whole."""
    assert annuity_value(rate, n) == pytest.approx(expected, rel=1e-15, abs=0.0)
