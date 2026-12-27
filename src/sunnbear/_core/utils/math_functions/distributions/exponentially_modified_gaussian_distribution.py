"""This module holds the log-density functions, the density and the CDF of the exponentially modified Gaussian (EMG).

The log-density functions use ``p(y) = exp(lambda^2/2 - lambda*y)*Phi(y - lambda)``: the density of a standard normal
variable plus an exponential one of rate ``lambda``, at ``mu = 0`` and ``sigma = 1``, without its factor ``lambda``;
``Phi`` and ``phi`` are the CDF and the density of the standard normal distribution. The module also holds the
normalized density and its logarithm.

The usual form, ``(lambda/2)*exp(...)*erfc(...)``, overflows: ``exp`` of
a large argument times a tiny ``erfc``.

The CDF is ``F(y) = Phi(y) - p(y)``, and ``p(y) = exp(lambda^2/2 - lambda*y)*Phi(y - lambda)`` equals
``phi(y)*M(lambda - y)``, with ``M`` the Mills ratio.

Left of 0, ``F(y) = phi(y)*(M(-y) - M(lambda - y))``, whose 2 Mills ratios nearly cancel where ``lambda`` is small
against ``|y|``. There the difference is computed as an integral
of positive terms, which `weighted_mills_ratio` gives: ``M(a) - M(a + lambda)`` is the integral of
``exp(-a*s - s^2/2)*(1 - e^(-lambda*s))`` over ``s`` from 0 to infinity.
"""

import math

import numba

from .cdf_difference import SupportType, make_cdf_difference
from .normal_distribution import (
    normal_cdf,
    normal_cdf_complement,
    normal_density,
    normal_log_cdf,
    normal_log_cdf_derivative,
    normal_log_cdf_plus_half_square,
    normal_log_cdf_ratio,
    normal_mills_ratio,
)
from .weighted_mills_ratio import weighted_mills_ratio

# Below this lambda, `exponentially_modified_gaussian_cdf` computes the CDF left of 0 as an integral. With a larger
# lambda, the closed form loses at most about a factor 1 + |y|/lambda of relative precision to cancellation, and the
# Gauss-Laguerre quadrature of the integral loses precision, because e^(-lambda*s) then falls much faster than the
# quadrature's weight function, which the docstring of `weighted_mills_ratio` describes.
_HIGHEST_LAMBDA_OF_INTEGRAL_FORM = 1.0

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
def exponentially_modified_gaussian_log_density_ratio(offset: float, r: float, lambda_: float) -> float:
    """Return ``log p(r + offset) - log p(r)``, with full precision next to ``offset = 0``.

    The difference is ``-lambda*offset + log(Phi(r + offset - lambda)/Phi(r - lambda))``, whose 2nd term
    `normal_log_cdf_ratio` gives.
    """
    return -lambda_ * offset + normal_log_cdf_ratio(offset, r - lambda_)


@numba.njit
def exponentially_modified_gaussian_log_density_derivative(y: float, lambda_: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-lambda + phi(y - lambda)/Phi(y - lambda)``."""
    return -lambda_ + normal_log_cdf_derivative(y - lambda_)


@numba.njit
def exponentially_modified_gaussian_log_normalized_density(y: float, lambda_: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) + log(lambda)``."""
    return exponentially_modified_gaussian_log_density(y, lambda_) + math.log(lambda_)


@numba.njit
def exponentially_modified_gaussian_density(y: float, lambda_: float) -> float:
    """Return the normalized density of the EMG distribution, ``lambda*p(y)``."""
    return math.exp(exponentially_modified_gaussian_log_normalized_density(y, lambda_))


@numba.njit
def exponentially_modified_gaussian_cdf(y: float, lambda_: float) -> float:
    """Return the CDF ``F(y) = Phi(y) - p(y)``, with full precision also where it is small, far in the left tail.

    Left of 0 with ``lambda`` below `_HIGHEST_LAMBDA_OF_INTEGRAL_FORM`, the CDF is ``phi(y)`` times the integral of the
    module docstring.
    """
    if y < 0.0 and lambda_ < _HIGHEST_LAMBDA_OF_INTEGRAL_FORM:
        return normal_density(y) * weighted_mills_ratio(_exponential_cdf, -y, (lambda_,))
    else:
        return normal_cdf(y) - _normal_cdf_minus_cdf(y, lambda_)


@numba.njit
def exponentially_modified_gaussian_cdf_complement(y: float, lambda_: float) -> float:
    """Return ``1 - F(y) = 1 - Phi(y) + p(y)``, a sum of 2 positive terms."""
    return normal_cdf_complement(y) + _normal_cdf_minus_cdf(y, lambda_)


# `exponentially_modified_gaussian_cdf_difference(offset, r, lambda_)` returns ``F(r + offset) - F(r)`` with full
# precision, also next to ``offset = 0``, as the module `cdf_difference` describes.
exponentially_modified_gaussian_cdf_difference = make_cdf_difference(
    support_type=SupportType.WHOLE_LINE,
    log_density_ratio=exponentially_modified_gaussian_log_density_ratio,
    log_density_derivative=exponentially_modified_gaussian_log_density_derivative,
    density=exponentially_modified_gaussian_density,
    cdf=exponentially_modified_gaussian_cdf,
    cdf_complement=exponentially_modified_gaussian_cdf_complement,
)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _normal_cdf_minus_cdf(y: float, lambda_: float) -> float:
    """Return ``Phi(y) - F(y) = p(y)``, the chance that the normal variable lies below `y` and the sum above.

    Below ``y = lambda``, ``p(y)`` is ``phi(y)*M(lambda - y)``; from ``y = lambda`` on,
    ``exp(lambda^2/2 - lambda*y)*Phi(y - lambda)``, whose exponent is at most ``-lambda^2/2``. Neither form overflows.
    """
    if y < lambda_:
        return normal_density(y) * normal_mills_ratio(lambda_ - y)
    else:
        return math.exp(lambda_ * (0.5 * lambda_ - y)) * normal_cdf(y - lambda_)


@numba.njit
def _exponential_cdf(s: float, lambda_: float) -> float:
    """Return ``1 - e^(-lambda*s)``, the CDF of the exponential distribution, the weight of the module's integral."""
    return -math.expm1(-lambda_ * s)
