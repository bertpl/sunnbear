"""This module holds the functions of the generalized extreme value distribution: its log-density, CDF and quantiles.

The CDF is ``F(y) = exp(-t)``, with ``t = (1 + xi*y)^(-1/xi)`` and ``xi`` the shape. The density is
``p(y) = t^(xi + 1)*e^-t``, which needs no normalizing constant. The sign of ``xi`` decides where the support lies:

- for ``xi > 0``, it is ``y > -1/xi``, and ``1 - F`` falls only as a power of ``y``;
- for ``xi = 0``, it is the whole line: ``t`` is ``e^-y``, its limit, which gives the Gumbel distribution;
- for ``xi < 0``, it is ``y < -1/xi``. The log-density functions need ``xi > -1``, for which ``p`` falls to 0 at that
  end.

The functions of ``y`` call those of the Gumbel distribution: ``t`` is ``e^-w``, with ``w(y) = log(1 + xi*y)/xi``, so
``F(y)`` is the Gumbel CDF at ``w(y)``, and ``p(y)`` is the Gumbel density at ``w(y)`` times ``e^(-xi*w(y))``.
"""

import math

import numba

from .gumbel_distribution import (
    gumbel_cdf_difference,
    gumbel_log_density,
    gumbel_log_density_derivative,
    gumbel_log_density_ratio,
)


@numba.njit
def generalized_extreme_value_log_density(y: float, xi: float) -> float:
    """Return ``log p(y) = -(1 + xi)*w - e^-w``, or minus infinity outside the support, for ``xi > -1``.

    ``w`` is ``log(1 + xi*y)/xi``, or `y` at ``xi = 0``.
    """
    w = _gumbel_position(y, xi)
    if math.isinf(w):
        return -math.inf
    else:
        return gumbel_log_density(w) - xi * w


@numba.njit
def generalized_extreme_value_log_density_ratio(offset: float, r: float, xi: float) -> float:
    """Return ``log p(r + offset) - log p(r)``, for `r` inside the support, with full precision next to ``offset = 0``.

    `xi` must be above -1. Where ``r + offset`` lies outside the support, the ratio is minus infinity.
    """
    w_difference = _gumbel_position_difference(offset, r, xi)
    if math.isinf(w_difference):
        return -math.inf
    else:
        return gumbel_log_density_ratio(w_difference, _gumbel_position(r, xi)) - xi * w_difference


@numba.njit
def generalized_extreme_value_log_density_derivative(y: float, xi: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(e^-w - 1 - xi)/(1 + xi*y)``, inside the support, for ``xi > -1``.

    ``w`` is ``log(1 + xi*y)/xi``, or `y` at ``xi = 0``. Where ``e^-w`` overflows, the derivative is infinity.
    """
    return (gumbel_log_density_derivative(_gumbel_position(y, xi)) - xi) / (1.0 + xi * y)


@numba.njit
def generalized_extreme_value_cdf_difference(offset: float, r: float, xi: float) -> float:
    """Return ``F(r + offset) - F(r)``, for `r` inside the support, with full precision also next to ``offset = 0``.

    Where ``r + offset`` lies outside the support, ``F(r + offset)`` is 0 or 1.
    """
    return gumbel_cdf_difference(_gumbel_position_difference(offset, r, xi), _gumbel_position(r, xi))


@numba.njit
def generalized_extreme_value_quantile(p: float, xi: float) -> float:
    """Return the inverse of the CDF, ``((-log(p))^-xi - 1)/xi``, for ``0 <= p <= 1``.

    At ``xi = 0``, the quantile is its limit ``-log(-log(p))``. At ``p = 0`` and ``p = 1``, the quantile is the
    support's lower and upper end, which is infinite for some ``xi``.
    """
    if p == 0.0:
        return _quantile_from_minus_log_probability(math.inf, xi)
    else:
        return _quantile_from_minus_log_probability(-math.log(p), xi)


@numba.njit
def generalized_extreme_value_quantile_of_complement(q: float, xi: float) -> float:
    """Return the quantile at the probability ``1 - q``, for ``0 <= q < 1``, with full precision also for a small `q`.

    `generalized_extreme_value_quantile` of the float ``1 - q`` loses the digits of `q` that the rounding of ``1 - q``
    drops.
    """
    return _quantile_from_minus_log_probability(-math.log1p(-q), xi)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _gumbel_position(y: float, xi: float) -> float:
    """Return ``w(y) = log(1 + xi*y)/xi``, the position of `y` on the Gumbel distribution's axis.

    At ``xi = 0``, it is `y`. Below the support, it is minus infinity, and above the support, infinity.
    """
    if xi == 0.0:
        return y
    elif xi * y > -1.0:
        return math.log1p(xi * y) / xi
    else:
        return math.copysign(math.inf, -xi)


@numba.njit
def _gumbel_position_difference(offset: float, r: float, xi: float) -> float:
    """Return ``w(r + offset) - w(r)``, for `r` inside the support, with full precision next to ``offset = 0``.

    ``1 + xi*(r + offset)`` is ``(1 + xi*r)*(1 + xi*z)``, with ``z = offset/(1 + xi*r)``, so the difference is ``w(z)``.
    """
    return _gumbel_position(offset / (1.0 + xi * r), xi)


@numba.njit
def _quantile_from_minus_log_probability(minus_log_probability: float, xi: float) -> float:
    """Return the quantile at the probability ``p`` from ``-log(p)``, which is infinity at ``p = 0``, and 0 at 1."""
    if minus_log_probability == math.inf and xi <= 0.0:
        return -math.inf
    elif minus_log_probability == 0.0 and xi >= 0.0:
        return math.inf
    elif minus_log_probability == math.inf or minus_log_probability == 0.0:
        return -1.0 / xi
    elif xi == 0.0:
        return -math.log(minus_log_probability)
    else:
        return math.expm1(-xi * math.log(minus_log_probability)) / xi
