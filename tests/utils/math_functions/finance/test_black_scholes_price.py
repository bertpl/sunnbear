import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import black_scholes_price

# The subtraction of the 2 terms of the price loses up to about 5 digits, so 60 digits leave the reference far more
# precise than float64.
_MPMATH_DIGITS = 60
_N_RANDOM_ARGUMENTS = 200


@pytest.mark.parametrize("log2_volatility_low, log2_volatility_high", [(-5, -3), (-3, -1), (-1, 1), (1, 5)])
def test_black_scholes_price_agrees_with_mpmath(log2_volatility_low, log2_volatility_high):
    """`black_scholes_price` is within 2e-12 of mpmath's value, relatively, on each range of the volatility, for
    ``k`` from 1/64 to 2 and prices above 1e-150."""
    # --- arrange ----------------------
    rng = random.Random(log2_volatility_low)
    arguments = [
        (2.0 ** rng.uniform(log2_volatility_low, log2_volatility_high), 2.0 ** rng.uniform(-6.0, 1.0))
        for _ in range(_N_RANDOM_ARGUMENTS)
    ]

    # --- act / assert -----------------
    n_compared = 0
    with mpmath.workdps(_MPMATH_DIGITS):
        for total_volatility, log_strike_over_forward in arguments:
            s, k = mpmath.mpf(total_volatility), mpmath.mpf(log_strike_over_forward)
            exact = mpmath.ncdf(-k / s + s / 2) - mpmath.exp(k) * mpmath.ncdf(-k / s - s / 2)
            if exact > 1e-150:
                error = abs(mpmath.mpf(black_scholes_price(total_volatility, log_strike_over_forward)) - exact)
                # the bound is twice the documented error, because the errors of `exp` and `erfc` differ between
                # platforms
                assert error <= 2e-12 * exact, (total_volatility, log_strike_over_forward)
                n_compared += 1
    assert n_compared > _N_RANDOM_ARGUMENTS / 2


@pytest.mark.parametrize(
    "total_volatility, expected", [(-1.0, 0.0), (0.0, 0.0), (1e-300, 0.0), (5e-324, 0.0), (1e3, 1.0)]
)
def test_black_scholes_price_at_its_limits(total_volatility, expected):
    """The price is 0 at and below a volatility of 0 and next to it, and rounds to 1 at a high volatility."""
    assert black_scholes_price(total_volatility, 0.5) == expected


def test_black_scholes_price_is_continuous_where_its_computation_changes():
    """On both sides of ``k/s = s/2``, where the computation changes, the price agrees with its closed form there."""
    # --- arrange ----------------------
    log_strike_over_forward = 0.5
    total_volatility = math.sqrt(2.0 * log_strike_over_forward)
    expected = 0.5 - math.exp(log_strike_over_forward) * 0.5 * math.erfc(total_volatility / math.sqrt(2.0))

    # --- act / assert -----------------
    for s in (total_volatility * (1.0 - 1e-15), total_volatility, total_volatility * (1.0 + 1e-15)):
        assert black_scholes_price(s, log_strike_over_forward) == pytest.approx(expected, rel=1e-14, abs=0.0)
