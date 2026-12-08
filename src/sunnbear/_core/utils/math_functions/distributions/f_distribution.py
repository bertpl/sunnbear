"""This module holds the log-density functions of the F distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = y^(nu1/2 - 1)*(1 + nu1*y/nu2)^(-(nu1 + nu2)/2)`` for ``y > 0``, the density without its
normalizing constant, with ``nu1`` and ``nu2`` the degrees of freedom of the numerator and the denominator: next to
the support's end 0, ``p`` behaves as ``y^(nu1/2 - 1)``, a pole for ``nu1 < 2``, and its tail falls as
``y^(-nu2/2 - 1)``.

The functions' names start with ``f_distribution_``, because a bare ``f_`` would read as the function ``f`` of a
formula.
"""

import math

import numba

from .helpers import log_position_ratio


@numba.njit
def f_distribution_log_density(y: float, nu1: float, nu2: float) -> float:
    """Return ``log p(y) = (nu1/2 - 1)*log(y) - (nu1 + nu2)/2*log1p(nu1*y/nu2)``, for ``y > 0``."""
    return (0.5 * nu1 - 1.0) * math.log(y) - 0.5 * (nu1 + nu2) * math.log1p(nu1 * y / nu2)


@numba.njit
def f_distribution_log_density_ratio(y: float, u: float, r: float, nu1: float, nu2: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``u = y - r = 0``.

    The ratio is ``(nu1/2 - 1)*log(y/r) - (nu1 + nu2)/2*log1p(nu1*u/(nu2 + nu1*r))``: the argument of ``log1p`` is
    ``(1 + nu1*y/nu2)/(1 + nu1*r/nu2) - 1``, written so that it keeps full precision next to ``y = r``. `u` is
    ``y - r``, which the caller computes with full precision there.
    """
    return (0.5 * nu1 - 1.0) * log_position_ratio(y, u, r) - 0.5 * (nu1 + nu2) * math.log1p(nu1 * u / (nu2 + nu1 * r))


@numba.njit
def f_distribution_log_density_derivative(y: float, nu1: float, nu2: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(nu1/2 - 1)/y - (nu1 + nu2)/2*nu1/(nu2 + nu1*y)``."""
    return (0.5 * nu1 - 1.0) / y - 0.5 * (nu1 + nu2) * nu1 / (nu2 + nu1 * y)
