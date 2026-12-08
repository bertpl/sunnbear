"""This module holds the log-density functions of the logit-normal distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = exp(-(logit(y) - mu)^2/(2*sigma^2))/(y*(1 - y))`` for ``0 < y < 1``, the density without
its normalizing constant: ``logit(y) = log(y/(1 - y))`` is normally distributed with mean ``mu`` and standard deviation
``sigma``. ``p`` is flat to all orders at both ends. Each function takes ``1 - y`` as an argument of its own, which the
caller computes with full precision next to the upper end.
"""

import math

import numba

from .helpers import log_position_ratio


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
    y: float, distance_to_upper_end: float, u: float, r: float, mu: float, sigma: float
) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``u = y - r = 0``.

    With ``v1 = log(y/r)``, ``v2 = log((1 - y)/(1 - r))`` and ``w = logit(r) - mu``, the ratio is
    ``-(v1 - v2)*(v1 - v2 + 2*w)/(2*sigma^2) - v1 - v2``: ``v1 - v2`` is ``logit(y) - logit(r)``, and the product is
    ``(logit(y) - mu)^2 - (logit(r) - mu)^2``, written so that it keeps full precision next to ``y = r``.
    `distance_to_upper_end` is ``1 - y``, and `u` is ``y - r``, which the caller computes with full precision there.
    """
    v1 = log_position_ratio(y, u, r)
    v2 = log_position_ratio(distance_to_upper_end, -u, 1.0 - r)
    w = math.log(r) - math.log1p(-r) - mu
    return -(v1 - v2) * (v1 - v2 + 2.0 * w) / (2.0 * sigma * sigma) - v1 - v2


@numba.njit
def logit_normal_log_density_derivative(y: float, distance_to_upper_end: float, mu: float, sigma: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-(logit(y) - mu)/sigma^2*(1/y + 1/(1 - y)) - 1/y + 1/(1 - y)``.

    `distance_to_upper_end` is ``1 - y``.
    """
    w = math.log(y) - math.log(distance_to_upper_end) - mu
    return -w / (sigma * sigma) * (1.0 / y + 1.0 / distance_to_upper_end) - 1.0 / y + 1.0 / distance_to_upper_end
