"""This module holds the log-density functions of the inverse gamma distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = y^(-alpha - 1)*exp(-1/y)`` for ``y > 0``, the density without its normalizing constant
``1/Gamma(alpha)``, with ``alpha`` the shape: the tail falls as ``y^(-alpha - 1)``, and the mode lies at
``1/(alpha + 1)``. ``p`` is flat to all orders at the support's end 0.
"""

import math

import numba

from .helpers import log_position_ratio


@numba.njit
def inverse_gamma_log_density(y: float, alpha: float) -> float:
    """Return ``log p(y) = -(alpha + 1)*log(y) - 1/y``, for ``y > 0``."""
    return -(alpha + 1.0) * math.log(y) - 1.0 / y


@numba.njit
def inverse_gamma_log_density_ratio(y: float, u: float, r: float, alpha: float) -> float:
    """Return ``log p(y) - log p(r) = -(alpha + 1)*log(y/r) + u/(r*y)``, with full precision next to ``u = y - r = 0``.

    The 2nd term is ``1/r - 1/y``. `u` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    # u/r/y divides by y last, so that a tiny y gives an infinite quotient, never a division by 0
    return -(alpha + 1.0) * log_position_ratio(y, u, r) + u / r / y


@numba.njit
def inverse_gamma_log_density_derivative(y: float, alpha: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(1/y - (alpha + 1))/y``."""
    return (1.0 / y - (alpha + 1.0)) / y
