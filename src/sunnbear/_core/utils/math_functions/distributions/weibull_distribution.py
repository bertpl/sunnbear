"""This module holds the functions of the Weibull distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = y^(k - 1)*exp(-y^k)`` for ``y > 0``, the density without its normalizing constant
``k``, with ``k`` the shape: next to the support's end 0, ``p`` behaves as ``y^(k - 1)``, a pole for ``k < 1``.
`weibull_log_normalized_density` is the logarithm of the normalized density.

The CDF is ``1 - exp(-y^k)``. The difference of 2 values of the CDF is ``exp(-r^k)*(1 - exp(-(y^k - r^k)))``, an exact
identity in which no 2 nearly equal values are subtracted, with ``y^k - r^k`` written so that it keeps full precision
next to ``y = r``.
"""

import math
import sys

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio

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
def weibull_log_density_ratio(y: float, offset: float, r: float, k: float) -> float:
    """Return ``log p(y) - log p(r) = (k - 1)*log(y/r) - (y^k - r^k)``, with full precision next to ``y = r``.

    Where ``y^k`` overflows, ``p(y)`` lies far below the smallest float, and the ratio is minus infinity. `offset` is
    ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    power_difference = _power_difference(y, offset, r, k)
    if power_difference == math.inf:
        return -math.inf
    else:
        return (k - 1.0) * log_position_ratio(y, offset, r) - power_difference


@numba.njit
def weibull_log_density_derivative(y: float, k: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``((k - 1) - k*y^k)/y``, or minus infinity where ``y^k`` overflows."""
    log_y = math.log(y)
    if k * log_y > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return ((k - 1.0) - k * math.exp(k * log_y)) / y


@numba.njit
def weibull_log_normalized_density(y: float, k: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) + log(k)``, for ``y > 0``."""
    return weibull_log_density(y, k) + math.log(k)


@numba.njit
def weibull_cdf(y: float, k: float) -> float:
    """Return the CDF ``1 - exp(-y^k)``, for ``y >= 0``, with full precision also where it is small."""
    return -math.expm1(-_power(y, k))


@numba.njit
def weibull_cdf_complement(y: float, k: float) -> float:
    """Return ``1 - F(y) = exp(-y^k)``, for ``y >= 0``."""
    return math.exp(-_power(y, k))


@numba.njit
def weibull_cdf_difference(y: float, offset: float, r: float, k: float) -> float:
    """Return ``F(y) - F(r) = -exp(-r^k)*expm1(-(y^k - r^k))``, for ``y > 0``, with full precision next to ``r``.

    Both factors keep their relative precision: ``expm1`` next to the root, and ``exp(-r^k)`` in the upper tail, where
    the CDF's complement is small.

    Below the root, ``-expm1(-(y^k - r^k))`` is at most ``exp(r^k)``, so the caller keeps ``r^k`` below the logarithm of
    the largest float. `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return -math.exp(-_power(r, k)) * math.expm1(-_power_difference(y, offset, r, k))


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _power(y: float, k: float) -> float:
    """Return ``y^k`` for ``y >= 0``, or infinity where it overflows."""
    if y == 0.0:
        return 0.0
    elif k * math.log(y) > _LOG_LARGEST_FLOAT:
        return math.inf
    else:
        return math.exp(k * math.log(y))


@numba.njit
def _power_difference(y: float, offset: float, r: float, k: float) -> float:
    """Return ``y^k - r^k``, with full precision next to ``offset = y - r = 0``, or infinity where ``y^k`` overflows.

    With ``v = log(y/r)``, the difference is ``r^k*expm1(k*v)``; where ``y^k`` exceeds ``2*r^k``, the 2 powers are
    subtracted, which loses at most 1 bit.
    """
    log_y_over_r = log_position_ratio(y, offset, r)
    if k * log_y_over_r <= _LOG_2:
        return _power(r, k) * math.expm1(k * log_y_over_r)
    else:
        return _power(y, k) - _power(r, k)
