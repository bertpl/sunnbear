"""This module holds the log-density functions of the Student's t distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = (1 + y^2/nu)^(-(nu + 1)/2)``, the density without its normalizing constant, with ``nu``
the degrees of freedom: its tails fall as ``|y|^(-nu - 1)``.
"""

import math

import numba


@numba.njit
def students_t_log_density(y: float, nu: float) -> float:
    """Return ``log p(y) = -(nu + 1)/2*log1p(y^2/nu)``."""
    return -0.5 * (nu + 1.0) * math.log1p(y * y / nu)


@numba.njit
def students_t_log_density_ratio(u: float, r: float, nu: float) -> float:
    """Return ``log p(r + u) - log p(r)``, with full precision next to ``u = 0``.

    The difference is ``-(nu + 1)/2*log1p(u*(2*r + u)/(nu + r^2))``.
    """
    return -0.5 * (nu + 1.0) * math.log1p(u * (2.0 * r + u) / (nu + r * r))


@numba.njit
def students_t_log_density_derivative(y: float, nu: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-(nu + 1)*y/(nu + y^2)``."""
    return -(nu + 1.0) * y / (nu + y * y)
