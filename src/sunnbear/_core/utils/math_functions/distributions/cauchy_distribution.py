"""This module holds the log-density functions and the density and CDF differences of the Cauchy distribution.

The functions use ``p(y) = 1/(1 + y^2)``, the density without its normalizing constant ``1/pi``;
`cauchy_log_normalized_density` is the logarithm of the normalized density.
"""

import math

import numba

_LOG_PI = math.log(math.pi)


@numba.njit
def cauchy_log_density(y: float) -> float:
    """Return ``log p(y) = -log1p(y^2)``."""
    return -math.log1p(y * y)


@numba.njit
def cauchy_log_density_ratio(offset: float, r: float) -> float:
    """Return ``log p(r + offset) - log p(r) = -log1p(offset*(2*r + offset)/(1 + r^2))``, precise next to ``r``."""
    return -math.log1p(offset * (2.0 * r + offset) / (1.0 + r * r))


@numba.njit
def cauchy_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-2*y/(1 + y^2)``."""
    return -2.0 * y / (1.0 + y * y)


@numba.njit
def cauchy_density_difference(offset: float, r: float) -> float:
    """Return ``p(r + offset) - p(r)`` as 1 fraction, ``-offset*(2*r + offset)/((1 + r^2)*(1 + (r + offset)^2))``.

    The difference of 2 values of ``p`` is rational, so the fraction keeps full precision next to ``offset = 0``.
    """
    y = r + offset
    return -offset * (2.0 * r + offset) / ((1.0 + r * r) * (1.0 + y * y))


@numba.njit
def cauchy_log_normalized_density(y: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) - log(pi)``."""
    return cauchy_log_density(y) - _LOG_PI


@numba.njit
def cauchy_cdf_difference(offset: float, r: float) -> float:
    """Return ``F(r + offset) - F(r)``, with ``F(y) = 1/2 + arctan(y)/pi``, with full precision next to ``r``.

    The difference ``arctan(y) - arctan(r)`` is the angle of ``(1 + r*y) + i*(y - r)``, ``atan2(offset, 1 + r*y)``,
    because both arctangents lie between ``-pi/2`` and ``pi/2``. ``1 + r*y`` cancels only where ``r*y`` is close to -1,
    where ``|offset|`` is at least 2 and the angle is close to ``pi/2``, so an error in ``1 + r*y`` hardly moves it.
    """
    return math.atan2(offset, 1.0 + r * (r + offset)) / math.pi
