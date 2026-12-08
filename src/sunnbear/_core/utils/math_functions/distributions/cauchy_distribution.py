"""This module holds the log-density functions of the Cauchy distribution.

They are the log-density, its difference between 2 positions and its derivative, and the difference of the density
itself between 2 positions.

The functions take ``p(y) = 1/(1 + y^2)``, the density without its normalizing constant ``1/pi``.
"""

import math

import numba


@numba.njit
def cauchy_log_density(y: float) -> float:
    """Return ``log p(y) = -log1p(y^2)``."""
    return -math.log1p(y * y)


@numba.njit
def cauchy_log_density_ratio(u: float, r: float) -> float:
    """Return ``log p(r + u) - log p(r) = -log1p(u*(2*r + u)/(1 + r^2))``, with full precision next to ``u = 0``."""
    return -math.log1p(u * (2.0 * r + u) / (1.0 + r * r))


@numba.njit
def cauchy_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-2*y/(1 + y^2)``."""
    return -2.0 * y / (1.0 + y * y)


@numba.njit
def cauchy_density_difference(u: float, r: float) -> float:
    """Return ``p(r + u) - p(r)`` as 1 fraction, ``-u*(2*r + u)/((1 + r^2)*(1 + (r + u)^2))``.

    The difference of 2 values of ``p`` is rational, so the fraction keeps full precision next to ``u = 0``.
    """
    y = r + u
    return -u * (2.0 * r + u) / ((1.0 + r * r) * (1.0 + y * y))
