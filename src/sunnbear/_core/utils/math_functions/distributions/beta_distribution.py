"""This module holds the log-density functions of the beta distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = y^(alpha - 1)*(1 - y)^(beta - 1)`` for ``0 < y < 1``, the density without its normalizing
constant ``1/B(alpha, beta)``. ``alpha`` and ``beta`` set the behavior at the lower and the upper end: a pole where the
parameter is below 1, a zero where it is above 1. Each function takes ``1 - y`` as an argument of its own, which the
caller computes with full precision next to the upper end.
"""

import math

import numba

from .helpers import log_position_ratio


@numba.njit
def beta_log_density(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return ``log p(y) = (alpha - 1)*log(y) + (beta - 1)*log(1 - y)``, for ``0 < y < 1``.

    `distance_to_upper_end` is ``1 - y``.
    """
    return (alpha - 1.0) * math.log(y) + (beta - 1.0) * math.log(distance_to_upper_end)


@numba.njit
def beta_log_density_ratio(
    y: float, distance_to_upper_end: float, u: float, r: float, alpha: float, beta: float
) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``u = y - r = 0``.

    The difference is ``(alpha - 1)*log(y/r) + (beta - 1)*log((1 - y)/(1 - r))``. `distance_to_upper_end` is ``1 - y``,
    and `u` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return (alpha - 1.0) * log_position_ratio(y, u, r) + (beta - 1.0) * log_position_ratio(
        distance_to_upper_end, -u, 1.0 - r
    )


@numba.njit
def beta_log_density_derivative(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(alpha - 1)/y - (beta - 1)/(1 - y)``.

    `distance_to_upper_end` is ``1 - y``.
    """
    return (alpha - 1.0) / y - (beta - 1.0) / distance_to_upper_end
