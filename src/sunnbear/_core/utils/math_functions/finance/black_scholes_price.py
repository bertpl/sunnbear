"""This module holds the price of an option in the Black-Scholes model.

References:
    - Black, F. & Scholes, M. (1973). The Pricing of Options and Corporate Liabilities. Journal of Political Economy,
      81(3), 637-654. https://doi.org/10.1086/260062
    - Black, F. (1976). The pricing of commodity contracts. Journal of Financial Economics, 3(1-2), 167-179, for the
      price in terms of the forward price. https://doi.org/10.1016/0304-405X(76)90024-6
"""

import math

import numba

from sunnbear._core.utils.math_functions.distributions import normal_cdf, normal_density, normal_mills_ratio


@numba.njit
def black_scholes_price(total_volatility: float, log_strike_over_forward: float) -> float:
    """Return ``Phi(-k/s + s/2) - exp(k)*Phi(-k/s - s/2)``, a call option's price.

    ``Phi`` is the CDF of the standard normal distribution, ``s`` is `total_volatility` and ``k`` is
    `log_strike_over_forward`. The price is divided by the discounted forward price. It rises from 0 at ``s = 0`` to 1,
    and is 0 for ``s <= 0``.

    At a volatility of at least 1/32, a price above 1e-150 has a relative error of at most 1e-12.

    Args:
        total_volatility: The volatility ``s`` over the option's whole life: the volatility per year times the square
            root of the number of years.
        log_strike_over_forward: The logarithm ``k`` of the ratio of the strike price to the forward price, above 0.
    """
    if total_volatility <= 0.0:
        return 0.0
    else:
        h = log_strike_over_forward / total_volatility
        t = 0.5 * total_volatility
        if h > t:
            # The 2 terms can nearly cancel here. Both contain the factor ``phi(h - t)``, with ``phi`` the density of
            # the normal distribution; without it, they are 2 values of the Mills ratio ``M(z) = (1 - Phi(z))/phi(z)``.
            return normal_density(h - t) * (normal_mills_ratio(h - t) - normal_mills_ratio(h + t))
        else:
            return normal_cdf(t - h) - math.exp(log_strike_over_forward) * normal_cdf(-h - t)
