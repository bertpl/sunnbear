"""This module holds the functions of the log-normal distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = exp(-log(y)^2/(2*sigma^2))/y`` for ``y > 0``, the density without its
normalizing constant ``1/(sigma*sqrt(2*pi))``, with ``sigma`` the standard deviation of ``log(y)``: the median lies at
1, and ``p`` is flat to all orders at the support's end 0. `log_normal_log_normalized_density` is the logarithm of the
normalized density.

The CDF is ``Phi(log(y)/sigma)``, with ``Phi`` the standard normal CDF, so the CDF's difference is a difference of
``Phi``, which `normal_cdf_difference` computes with full precision.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio

from .normal_distribution import normal_cdf, normal_cdf_complement, normal_cdf_difference

_LOG_SQRT_2PI = 0.5 * math.log(2.0 * math.pi)


@numba.njit
def log_normal_log_density(y: float, sigma: float) -> float:
    """Return ``log p(y) = -log(y)^2/(2*sigma^2) - log(y)``, for ``y > 0``."""
    log_y = math.log(y)
    return -log_y * log_y / (2.0 * sigma * sigma) - log_y


@numba.njit
def log_normal_log_density_ratio(y: float, offset: float, r: float, sigma: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``offset = y - r = 0``.

    With ``v = log(y/r)``, the ratio is ``-v*(2*log(r) + v)/(2*sigma^2) - v``: ``v*(2*log(r) + v)`` is
    ``log(y)^2 - log(r)^2``, written so that it keeps full precision next to ``y = r``. `offset` is ``y - r``, which the
    caller computes with full precision there.
    """
    log_y_over_r = log_position_ratio(y, offset, r)
    return -log_y_over_r * (2.0 * math.log(r) + log_y_over_r) / (2.0 * sigma * sigma) - log_y_over_r


@numba.njit
def log_normal_log_density_derivative(y: float, sigma: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-(log(y)/sigma^2 + 1)/y``."""
    return -(math.log(y) / (sigma * sigma) + 1.0) / y


@numba.njit
def log_normal_log_normalized_density(y: float, sigma: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) - log(sigma) - log(sqrt(2*pi))``, for ``y > 0``."""
    return log_normal_log_density(y, sigma) - math.log(sigma) - _LOG_SQRT_2PI


@numba.njit
def log_normal_cdf(y: float, sigma: float) -> float:
    """Return the CDF ``Phi(log(y)/sigma)``, for ``y > 0``."""
    return normal_cdf(math.log(y) / sigma)


@numba.njit
def log_normal_cdf_complement(y: float, sigma: float) -> float:
    """Return ``1 - F(y) = 1 - Phi(log(y)/sigma)``, for ``y > 0``, with full precision also where it is small."""
    return normal_cdf_complement(math.log(y) / sigma)


@numba.njit
def log_normal_cdf_difference(y: float, offset: float, r: float, sigma: float) -> float:
    """Return ``F(y) - F(r)``, for ``y > 0``, with full precision also next to ``offset = y - r = 0``.

    The difference is ``Phi(log(r)/sigma + v/sigma) - Phi(log(r)/sigma)``, with ``v = log(y/r)``;
    `normal_cdf_difference` computes it from ``v/sigma``, which keeps full precision next to the root. `offset` is ``y -
    r``, which the caller computes with full precision next to ``y = r``.
    """
    return normal_cdf_difference(log_position_ratio(y, offset, r) / sigma, math.log(r) / sigma)
