"""This module holds the log-density functions of the wrapped Cauchy distribution.

They are the log-density, its difference between 2 positions and its derivative, and the difference of the density
itself between 2 positions.

The functions take ``p(y) = 1/(sinh(gamma/2)^2 + sin(y/2)^2)``, the density without its normalizing constant, with its
mode at 0. ``gamma`` is the scale of the Cauchy density that ``p`` wraps around the circle: a narrow peak when small, a
flat wave when large. The identity ``sin(y/2)^2 - sin(r/2)^2 = sin(u/2)*sin(r + u/2)``, with ``u = y - r``, gives the
ratio and the difference of 2 values of ``p`` with full precision next to ``u = 0``.
"""

import math

import numba


@numba.njit
def wrapped_cauchy_reciprocal_density(y: float, gamma: float) -> float:
    """Return ``1/p(y) = sinh(gamma/2)^2 + sin(y/2)^2``."""
    return math.sinh(0.5 * gamma) ** 2 + math.sin(0.5 * y) ** 2


@numba.njit
def wrapped_cauchy_log_density(y: float, gamma: float) -> float:
    """Return ``log p(y) = -log(sinh(gamma/2)^2 + sin(y/2)^2)``."""
    return -math.log(wrapped_cauchy_reciprocal_density(y, gamma))


@numba.njit
def wrapped_cauchy_log_density_ratio(u: float, r: float, gamma: float) -> float:
    """Return ``log p(r + u) - log p(r)``, with full precision next to ``u = 0``.

    The difference is ``-log1p(sin(u/2)*sin(r + u/2)*p(r))``.
    """
    return -math.log1p(math.sin(0.5 * u) * math.sin(r + 0.5 * u) / wrapped_cauchy_reciprocal_density(r, gamma))


@numba.njit
def wrapped_cauchy_log_density_derivative(y: float, gamma: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-sin(y)/2*p(y)``."""
    return -0.5 * math.sin(y) / wrapped_cauchy_reciprocal_density(y, gamma)


@numba.njit
def wrapped_cauchy_density_difference(u: float, r: float, gamma: float) -> float:
    """Return ``p(r + u) - p(r)``, with full precision next to ``u = 0``.

    The difference is computed as 1 product, ``-sin(u/2)*sin(r + u/2)*p(r + u)*p(r)``.
    """
    reciprocal_density_at_root = wrapped_cauchy_reciprocal_density(r, gamma)
    reciprocal_density = wrapped_cauchy_reciprocal_density(r + u, gamma)
    return -math.sin(0.5 * u) * math.sin(r + 0.5 * u) / (reciprocal_density * reciprocal_density_at_root)
