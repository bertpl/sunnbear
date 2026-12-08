"""This module holds the log-density functions of the Laplace distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = exp(-|y|)``, the density without its normalizing constant ``1/2``.
"""

import numba

from sunnbear._core.utils.math_functions.elementary import abs_value_difference, sign


@numba.njit
def laplace_log_density(y: float) -> float:
    """Return ``log p(y) = -|y|``."""
    return -abs(y)


@numba.njit
def laplace_log_density_ratio(u: float, r: float) -> float:
    """Return ``log p(r + u) - log p(r) = -(|r + u| - |r|)``, with ``|r + u| - |r|`` from `abs_value_difference`."""
    return -abs_value_difference(r, u)


@numba.njit
def laplace_log_density_derivative(y: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-sign(y)``; at the cusp ``y = 0``, where it does not exist, 0."""
    return -sign(y)
