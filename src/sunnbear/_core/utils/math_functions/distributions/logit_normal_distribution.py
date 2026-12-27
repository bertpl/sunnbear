"""This module holds the log-density functions and the CDF difference of the logit-normal distribution.

The log-density functions use ``p(y) = exp(-(logit(y) - mu)^2/(2*sigma^2))/(y*(1 - y))`` for ``0 < y < 1``, the density
without its normalizing constant ``1/(sigma*sqrt(2*pi))``: ``logit(y) = log(y/(1 - y))`` is normally distributed with
mean ``mu`` and standard deviation ``sigma``. ``p`` is flat to all orders at both ends.

The CDF is the normal CDF of ``z = (logit(y) - mu)/sigma``, so the CDF difference calls those of the normal
distribution with ``z``.

Each function takes ``1 - y`` as an argument of its own, which the caller computes with full precision next to the upper
end.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio

from .normal_distribution import (
    normal_cdf,
    normal_cdf_complement,
    normal_cdf_difference,
    normal_log_normalized_density,
)


@numba.njit
def logit_normal_log_density(y: float, distance_to_upper_end: float, mu: float, sigma: float) -> float:
    """Return ``log p(y) = -(logit(y) - mu)^2/(2*sigma^2) - log(y) - log(1 - y)``, for ``0 < y < 1``.

    `distance_to_upper_end` is ``1 - y``.
    """
    log_y = math.log(y)
    log_distance_to_upper_end = math.log(distance_to_upper_end)
    w = log_y - log_distance_to_upper_end - mu
    return -w * w / (2.0 * sigma * sigma) - log_y - log_distance_to_upper_end


@numba.njit
def logit_normal_log_density_ratio(
    y: float, distance_to_upper_end: float, offset: float, r: float, mu: float, sigma: float
) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``offset = y - r = 0``.

    With ``v1 = log(y/r)``, ``v2 = log((1 - y)/(1 - r))`` and ``w = logit(r) - mu``, the ratio is
    ``-(v1 - v2)*(v1 - v2 + 2*w)/(2*sigma^2) - v1 - v2``: ``v1 - v2`` is ``logit(y) - logit(r)``, and the product is
    ``(logit(y) - mu)^2 - (logit(r) - mu)^2``, written so that it keeps full precision next to ``y = r``.

    `distance_to_upper_end` is ``1 - y``, and `offset` is ``y - r``, which the caller computes with full precision next
    to ``y = r``.
    """
    v1 = log_position_ratio(y, offset, r)
    v2 = log_position_ratio(distance_to_upper_end, -offset, 1.0 - r)
    w = math.log(r) - math.log1p(-r) - mu
    return -(v1 - v2) * (v1 - v2 + 2.0 * w) / (2.0 * sigma * sigma) - v1 - v2


@numba.njit
def logit_normal_log_density_derivative(y: float, distance_to_upper_end: float, mu: float, sigma: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-(logit(y) - mu)/sigma^2*(1/y + 1/(1 - y)) - 1/y + 1/(1 - y)``.

    `distance_to_upper_end` is ``1 - y``.
    """
    w = math.log(y) - math.log(distance_to_upper_end) - mu
    return -w / (sigma * sigma) * (1.0 / y + 1.0 / distance_to_upper_end) - 1.0 / y + 1.0 / distance_to_upper_end


@numba.njit
def logit_normal_log_normalized_density(y: float, distance_to_upper_end: float, mu: float, sigma: float) -> float:
    """Return the log of the normalized density, ``log p(y) - log(sigma*sqrt(2*pi))``, for ``0 < y < 1``.

    It is finite also where the density itself underflows to 0. `distance_to_upper_end` is ``1 - y``.
    """
    z = _standardized_logit(y, distance_to_upper_end, mu, sigma)
    return normal_log_normalized_density(z) - math.log(sigma) - math.log(y) - math.log(distance_to_upper_end)


@numba.njit
def logit_normal_cdf_difference(
    y: float, distance_to_upper_end: float, offset: float, r: float, mu: float, sigma: float
) -> float:
    """Return ``F(y) - F(r)`` for ``0 < r < 1``, with full precision next to ``offset = y - r = 0``.

    Past a support end, ``F`` is 0 or 1. Inside the support, the difference is ``Phi(z_r + dz) - Phi(z_r)``, with
    ``Phi`` the normal CDF, ``z_r = (logit(r) - mu)/sigma`` and ``dz = (logit(y) - logit(r))/sigma``.
    `normal_cdf_difference` keeps full precision next to ``dz = 0``, and ``dz`` comes from ``v1 - v2``, with
    ``v1 = log(y/r)`` and ``v2 = log((1 - y)/(1 - r))``, each with full precision next to ``y = r``.

    `distance_to_upper_end` is ``1 - y``, and `offset` is ``y - r``, which the caller computes with full precision next
    to ``y = r``.
    """
    z_r = _standardized_logit(r, 1.0 - r, mu, sigma)
    if y <= 0.0:
        return -normal_cdf(z_r)
    elif distance_to_upper_end <= 0.0:
        return normal_cdf_complement(z_r)
    else:
        v1 = log_position_ratio(y, offset, r)
        v2 = log_position_ratio(distance_to_upper_end, -offset, 1.0 - r)
        return normal_cdf_difference((v1 - v2) / sigma, z_r)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _standardized_logit(y: float, distance_to_upper_end: float, mu: float, sigma: float) -> float:
    """Return ``z = (logit(y) - mu)/sigma``, the argument of the normal CDF; `distance_to_upper_end` is ``1 - y``."""
    return (math.log(y) - math.log(distance_to_upper_end) - mu) / sigma
