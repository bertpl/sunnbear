"""This module holds the functions of the Burr XII distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = y^(beta - 1)/(1 + y^beta)^(k + 1)`` for ``y > 0``, the density without its
normalizing constant ``beta*k``.

Both ``beta`` and ``k`` are shapes: ``p`` behaves as ``y^(beta - 1)`` next to the support's end 0, a pole for
``beta < 1``, and as ``y^(-beta*k - 1)`` in its tail. `burr_xii_log_normalized_density` is the logarithm of the
normalized density.

The CDF is ``F(y) = 1 - (1 + y^beta)^-k``.

``log(1 + y^beta)`` is computed as ``softplus(z) = log(1 + e^z)`` with ``z = beta*log(y)``, which does not overflow for
any ``y``.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio

from .logistic_distribution import logistic, softplus, softplus_difference


@numba.njit
def burr_xii_log_density(y: float, beta: float, k: float) -> float:
    """Return ``log p(y) = (beta - 1)*log(y) - (k + 1)*softplus(beta*log(y))``, for ``y > 0``."""
    log_y = math.log(y)
    return (beta - 1.0) * log_y - (k + 1.0) * softplus(beta * log_y)


@numba.njit
def burr_xii_log_density_ratio(y: float, offset: float, r: float, beta: float, k: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``offset = y - r = 0``.

    `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return (beta - 1.0) * log_position_ratio(y, offset, r) - (k + 1.0) * _power_log1p_difference(y, offset, r, beta)


@numba.njit
def burr_xii_log_density_derivative(y: float, beta: float, k: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``((beta - 1) - (k + 1)*beta*logistic(beta*log(y)))/y``."""
    return ((beta - 1.0) - (k + 1.0) * beta * logistic(beta * math.log(y))) / y


@numba.njit
def burr_xii_log_normalized_density(y: float, beta: float, k: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) + log(beta*k)``, for ``y > 0``."""
    return burr_xii_log_density(y, beta, k) + math.log(beta * k)


@numba.njit
def burr_xii_cdf(y: float, beta: float, k: float) -> float:
    """Return the CDF ``1 - (1 + y^beta)^-k``, for ``y > 0``, with full precision also where it is small."""
    return -math.expm1(-k * softplus(beta * math.log(y)))


@numba.njit
def burr_xii_cdf_complement(y: float, beta: float, k: float) -> float:
    """Return ``1 - F(y) = (1 + y^beta)^-k``, for ``y > 0``, with full precision also where it is small."""
    return math.exp(-k * softplus(beta * math.log(y)))


@numba.njit
def burr_xii_cdf_difference(y: float, offset: float, r: float, beta: float, k: float) -> float:
    """Return ``F(y) - F(r)``, for ``y > 0``, with full precision also next to ``offset = y - r = 0``.

    With ``s = k*(log(1 + y^beta) - log(1 + r^beta))``, the difference is ``-(1 - F(r))*expm1(-s)`` for ``s >= 0``, and
    ``(1 - F(y))*expm1(s)`` for ``s < 0``: the argument of ``expm1`` is at most 0, so it never overflows.

    `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    s = k * _power_log1p_difference(y, offset, r, beta)
    if s >= 0.0:
        return -burr_xii_cdf_complement(r, beta, k) * math.expm1(-s)
    else:
        return burr_xii_cdf_complement(y, beta, k) * math.expm1(s)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _power_log1p_difference(y: float, offset: float, r: float, beta: float) -> float:
    """Return ``log(1 + y^beta) - log(1 + r^beta)``, with full precision next to ``offset = y - r = 0``.

    Both terms are values of softplus, and `softplus_difference` computes their difference with full precision next to
    ``y = r``.

    Where ``beta*log(y/r)`` is above 1, the 2 values of softplus are subtracted directly, because for ``r < 1`` the sum
    ``beta*log(r) + beta*log(y/r)`` can cancel leading digits, which ``beta*log(y)`` does not. The subtraction loses
    about ``log2(beta*log(r))`` bits where ``beta*log(r)`` is large, and at most 2 bits elsewhere.
    """
    log_power_ratio = beta * log_position_ratio(y, offset, r)
    if log_power_ratio <= 1.0:
        return softplus_difference(beta * math.log(r), log_power_ratio)
    else:
        return softplus(beta * math.log(y)) - softplus(beta * math.log(r))
