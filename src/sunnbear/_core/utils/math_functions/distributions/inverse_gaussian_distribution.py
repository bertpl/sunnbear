"""This module holds the log-density functions of the inverse Gaussian distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = y^(-3/2)*exp(-lambda*(y - 1)^2/(2*y))`` for ``y > 0``, the density with mean 1 without its
normalizing constant, flat to all orders at the support's end 0. ``lambda`` is the shape: a small value puts the mode
next to the support's end, with a long tail; a large value gives a nearly normal bell around 1.
"""

import math

import numba

from .helpers import log_position_ratio


@numba.njit
def inverse_gaussian_log_density(y: float, lambda_: float) -> float:
    """Return ``log p(y) = -3/2*log(y) - lambda/2*(y - 1)^2/y``, for ``y > 0``."""
    return -1.5 * math.log(y) - 0.5 * lambda_ * (y - 1.0) * (y - 1.0) / y


@numba.njit
def inverse_gaussian_log_density_ratio(y: float, u: float, r: float, lambda_: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``u = y - r = 0``.

    The ratio is ``-3/2*log(y/r) - lambda/2*u*(1 - 1/(r*y))``. Its 2nd term is ``-lambda/2`` times
    ``(y - 1)^2/y - (r - 1)^2/r``, written as a multiple of ``u``: next to ``y = r``, the 2 quotients are nearly equal,
    and subtracting them would cancel their leading digits. `u` is ``y - r``, which the caller computes with full
    precision there.
    """
    # u/r/y divides by y last, so that a tiny y gives an infinite quotient, never a division by 0
    return -1.5 * log_position_ratio(y, u, r) - 0.5 * lambda_ * (u - u / r / y)


@numba.njit
def inverse_gaussian_log_density_derivative(y: float, lambda_: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-3/(2*y) - lambda/2*(1 - 1/y^2)``."""
    return -1.5 / y - 0.5 * lambda_ * (1.0 - 1.0 / y / y)
