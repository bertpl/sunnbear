"""This module holds the log-density functions of the exponentially modified Gaussian (EMG) distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = exp(lambda^2/2 - lambda*y)*Phi(y - lambda)``: the density of a standard normal variable
plus an exponential one of rate ``lambda``, at ``mu = 0`` and ``sigma = 1``, without its factor ``lambda``; ``Phi`` is
the CDF of the standard normal distribution. The usual form, ``(lambda/2)*exp(...)*erfc(...)``, overflows: ``exp`` of
a large argument times a tiny ``erfc``.
"""

import numba

from .normal_distribution import (
    normal_log_cdf,
    normal_log_cdf_derivative,
    normal_log_cdf_plus_half_square,
    normal_log_cdf_ratio,
)

# Below this w = y - lambda, `exponentially_modified_gaussian_log_density` leaves out the large terms of log p(y) that
# cancel.
_LOWEST_W_OF_PLAIN_LOG_CDF = -5.0


@numba.njit
def exponentially_modified_gaussian_log_density(y: float, lambda_: float) -> float:
    """Return ``log p(y) = lambda^2/2 - lambda*y + log Phi(y - lambda)``.

    Where ``w = y - lambda`` lies below `_LOWEST_W_OF_PLAIN_LOG_CDF`, the logarithm is ``-y^2/2`` plus
    `normal_log_cdf_plus_half_square` at ``w``: the terms ``lambda^2/2 - lambda*y - w^2/2`` sum to ``-y^2/2``, and the
    function writes that sum directly, because its large terms would cancel.
    """
    w = y - lambda_
    if w < _LOWEST_W_OF_PLAIN_LOG_CDF:
        return -0.5 * y * y + normal_log_cdf_plus_half_square(w)
    else:
        return lambda_ * (0.5 * lambda_ - y) + normal_log_cdf(w)


@numba.njit
def exponentially_modified_gaussian_log_density_ratio(u: float, r: float, lambda_: float) -> float:
    """Return ``log p(r + u) - log p(r)``, with full precision next to ``u = 0``.

    The difference is ``-lambda*u + log(Phi(r + u - lambda)/Phi(r - lambda))``, whose 2nd term `normal_log_cdf_ratio`
    gives.
    """
    return -lambda_ * u + normal_log_cdf_ratio(r - lambda_, u)


@numba.njit
def exponentially_modified_gaussian_log_density_derivative(y: float, lambda_: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-lambda + phi(y - lambda)/Phi(y - lambda)``."""
    return -lambda_ + normal_log_cdf_derivative(y - lambda_)
