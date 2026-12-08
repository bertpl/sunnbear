"""This module holds the log-density functions of the skew normal distribution.

They are the log-density, its difference between 2 positions, and its derivative.

The functions take ``p(y) = exp(-y^2/2)*Phi(alpha*y)``, the density without its normalizing constant
``2/sqrt(2*pi)``, with ``Phi`` the CDF of the standard normal distribution and ``alpha`` the skewness: the normal
density at 0, the half-normal density as it grows.
"""

import numba

from .normal_distribution import normal_log_cdf, normal_log_cdf_derivative, normal_log_cdf_ratio


@numba.njit
def skew_normal_log_density(y: float, alpha: float) -> float:
    """Return ``log p(y) = -y^2/2 + log Phi(alpha*y)``, also where ``Phi(alpha*y)`` underflows."""
    return -0.5 * y * y + normal_log_cdf(alpha * y)


@numba.njit
def skew_normal_log_density_ratio(u: float, r: float, alpha: float) -> float:
    """Return ``log p(r + u) - log p(r)``, with full precision next to ``u = 0``.

    The difference is ``-u*(2*r + u)/2 + log(Phi(alpha*(r + u))/Phi(alpha*r))``, whose 2nd term `normal_log_cdf_ratio`
    gives.
    """
    return -0.5 * u * (2.0 * r + u) + normal_log_cdf_ratio(alpha * r, alpha * u)


@numba.njit
def skew_normal_log_density_derivative(y: float, alpha: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-y + alpha*phi(alpha*y)/Phi(alpha*y)``."""
    return -y + alpha * normal_log_cdf_derivative(alpha * y)
