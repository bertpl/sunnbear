"""This module holds the log-density functions of the log-logistic distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = y^(beta - 1)/(1 + y^beta)^2`` for ``y > 0``, the density without its normalizing constant
``beta``, with ``beta`` the shape: ``p`` behaves as ``y^(beta - 1)`` next to the support's end 0, a pole for
``beta < 1``, and as ``y^(-beta - 1)`` in its tail. ``log(1 + y^beta)`` is softplus of ``beta*log(y)``.
"""

import math

import numba

from .helpers import log_position_ratio
from .logistic_distribution import logistic, softplus, softplus_difference


@numba.njit
def log_logistic_log_density(y: float, beta: float) -> float:
    """Return ``log p(y) = (beta - 1)*log(y) - 2*softplus(beta*log(y))``, for ``y > 0``."""
    log_y = math.log(y)
    return (beta - 1.0) * log_y - 2.0 * softplus(beta * log_y)


@numba.njit
def log_logistic_log_density_ratio(y: float, u: float, r: float, beta: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``u = y - r = 0``.

    With ``v = log(y/r)``, the ratio is ``(beta - 1)*v - 2*(softplus(beta*log(r) + beta*v) - softplus(beta*log(r)))``;
    `softplus_difference` gives the difference of the 2 values of softplus with full precision next to ``y = r``. `u`
    is ``y - r``, which the caller computes with full precision there.
    """
    log_y_over_r = log_position_ratio(y, u, r)
    if beta * log_y_over_r <= 1.0:
        softplus_change = softplus_difference(beta * math.log(r), beta * log_y_over_r)
    else:
        # expm1(beta*log_y_over_r) in softplus_difference can overflow here; this far from the root, the plain
        # subtraction loses at most about 8 bits within the recipes' ranges of beta and r
        softplus_change = softplus(beta * math.log(y)) - softplus(beta * math.log(r))
    return (beta - 1.0) * log_y_over_r - 2.0 * softplus_change


@numba.njit
def log_logistic_log_density_derivative(y: float, beta: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``((beta - 1) - 2*beta*logistic(beta*log(y)))/y``."""
    return ((beta - 1.0) - 2.0 * beta * logistic(beta * math.log(y))) / y
