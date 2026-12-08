"""This module holds the log-density functions of the Weibull distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = y^(k - 1)*exp(-y^k)`` for ``y > 0``, the density without its normalizing constant ``k``,
with ``k`` the shape: next to the support's end 0, ``p`` behaves as ``y^(k - 1)``, a pole for ``k < 1``.
"""

import math
import sys

import numba

from .helpers import log_position_ratio

# Where ``k*log(y)`` exceeds this value, ``y^k`` overflows.
_LOG_LARGEST_FLOAT = math.log(sys.float_info.max)

# Where ``k*log(y/r)`` exceeds this value, ``y^k`` exceeds ``2*r^k``.
_LOG_2 = math.log(2.0)


@numba.njit
def weibull_log_density(y: float, k: float) -> float:
    """Return ``log p(y) = (k - 1)*log(y) - y^k``, for ``y > 0``, or minus infinity where ``y^k`` overflows."""
    log_y = math.log(y)
    if k * log_y > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return (k - 1.0) * log_y - math.exp(k * log_y)


@numba.njit
def weibull_log_density_ratio(y: float, u: float, r: float, k: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``u = y - r = 0``.

    With ``v = log(y/r)``, the ratio is ``(k - 1)*v - r^k*expm1(k*v)``: the 2nd term is ``y^k - r^k``, written so that
    it keeps full precision next to ``y = r``; where ``y^k`` exceeds ``2*r^k``, the 2 powers are subtracted, which loses
    at most 1 bit. Where ``y^k`` overflows, ``p(y)`` lies far below the smallest float, and the ratio is minus infinity.
    `u` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    if k * math.log(y) > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        log_y_over_r = log_position_ratio(y, u, r)
        if k * log_y_over_r <= _LOG_2:
            power_difference = math.exp(k * math.log(r)) * math.expm1(k * log_y_over_r)
        else:
            power_difference = math.exp(k * math.log(y)) - math.exp(k * math.log(r))
        return (k - 1.0) * log_y_over_r - power_difference


@numba.njit
def weibull_log_density_derivative(y: float, k: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``((k - 1) - k*y^k)/y``, or minus infinity where ``y^k`` overflows."""
    log_y = math.log(y)
    if k * log_y > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return ((k - 1.0) - k * math.exp(k * log_y)) / y
