"""This module holds the log-density functions of the chi distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = y^(k - 1)*exp(-y^2/2)`` for ``y > 0``, the density without its normalizing constant, with
``k`` the degrees of freedom: next to the support's end 0, ``p`` behaves as ``y^(k - 1)``, and its tail is Gaussian.
"""

import math

import numba

from .helpers import log_position_ratio


@numba.njit
def chi_log_density(y: float, k: float) -> float:
    """Return ``log p(y) = (k - 1)*log(y) - y^2/2``, for ``y > 0``."""
    return (k - 1.0) * math.log(y) - 0.5 * y * y


@numba.njit
def chi_log_density_ratio(y: float, u: float, r: float, k: float) -> float:
    """Return ``log p(y) - log p(r) = (k - 1)*log(y/r) - u*(2*r + u)/2``, with full precision next to ``u = y - r = 0``.

    `u` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return (k - 1.0) * log_position_ratio(y, u, r) - 0.5 * u * (2.0 * r + u)


@numba.njit
def chi_log_density_derivative(y: float, k: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(k - 1)/y - y``."""
    return (k - 1.0) / y - y
