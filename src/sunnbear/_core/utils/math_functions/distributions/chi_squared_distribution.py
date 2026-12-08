"""This module holds the log-density functions of the chi-squared distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = y^(nu/2 - 1)*exp(-y/2)`` for ``y > 0``, the density without its normalizing constant, with
``nu`` the degrees of freedom: next to the support's end 0, ``p`` behaves as ``y^(nu/2 - 1)``, a pole for ``nu < 2``.
"""

import math

import numba

from .helpers import log_position_ratio


@numba.njit
def chi_squared_log_density(y: float, nu: float) -> float:
    """Return ``log p(y) = (nu/2 - 1)*log(y) - y/2``, for ``y > 0``."""
    return (0.5 * nu - 1.0) * math.log(y) - 0.5 * y


@numba.njit
def chi_squared_log_density_ratio(y: float, u: float, r: float, nu: float) -> float:
    """Return ``log p(y) - log p(r) = (nu/2 - 1)*log(y/r) - u/2``, with full precision next to ``u = y - r = 0``.

    `u` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return (0.5 * nu - 1.0) * log_position_ratio(y, u, r) - 0.5 * u


@numba.njit
def chi_squared_log_density_derivative(y: float, nu: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(nu/2 - 1)/y - 1/2``."""
    return (0.5 * nu - 1.0) / y - 0.5
