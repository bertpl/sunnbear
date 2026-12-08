"""This module holds the log-density functions of the log-normal distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = exp(-log(y)^2/(2*sigma^2))/y`` for ``y > 0``, the density without its normalizing
constant, with ``sigma`` the standard deviation of ``log(y)``: the median lies at 1, and ``p`` is flat to all orders at
the support's end 0.
"""

import math

import numba

from .helpers import log_position_ratio


@numba.njit
def log_normal_log_density(y: float, sigma: float) -> float:
    """Return ``log p(y) = -log(y)^2/(2*sigma^2) - log(y)``, for ``y > 0``."""
    log_y = math.log(y)
    return -log_y * log_y / (2.0 * sigma * sigma) - log_y


@numba.njit
def log_normal_log_density_ratio(y: float, u: float, r: float, sigma: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``u = y - r = 0``.

    With ``v = log(y/r)``, the ratio is ``-v*(2*log(r) + v)/(2*sigma^2) - v``: ``v*(2*log(r) + v)`` is
    ``log(y)^2 - log(r)^2``, written so that it keeps full precision next to ``y = r``. `u` is ``y - r``, which the
    caller computes with full precision there.
    """
    log_y_over_r = log_position_ratio(y, u, r)
    return -log_y_over_r * (2.0 * math.log(r) + log_y_over_r) / (2.0 * sigma * sigma) - log_y_over_r


@numba.njit
def log_normal_log_density_derivative(y: float, sigma: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-(log(y)/sigma^2 + 1)/y``."""
    return -(math.log(y) / (sigma * sigma) + 1.0) / y
