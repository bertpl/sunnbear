"""This module holds the functions of the inverse Gaussian distribution: its log-density, its CDF and CDF difference.

The log-density functions use ``p(y) = y^(-3/2)*exp(-lambda*(y - 1)^2/(2*y))`` for ``y > 0``, the density with mean 1
without its normalizing constant ``sqrt(lambda/(2*pi))``, flat to all orders at the support's end 0.

``lambda`` is the shape: a small value puts the mode next to the support's end, with a long tail; a large value gives a
nearly normal bell around 1.

`inverse_gaussian_density` is the normalized density, and `inverse_gaussian_log_normalized_density` its logarithm.

The CDF is ``Phi(z1) + exp(2*lambda)*Phi(-z2)``, with ``Phi`` the standard normal CDF, ``z1 = sqrt(lambda/y)*(y - 1)``
and ``z2 = sqrt(lambda/y)*(y + 1)``. ``z2^2 = z1^2 + 4*lambda``, so ``exp(2*lambda)*phi(z2) = phi(z1)``, with ``phi``
the standard normal density; the functions use that identity to keep ``exp(2*lambda)`` from overflowing.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio

from .cdf_difference import SupportType, make_cdf_difference
from .normal_distribution import normal_cdf, normal_cdf_complement, normal_density, normal_mills_ratio

_LOG_SQRT_2PI = 0.5 * math.log(2.0 * math.pi)


@numba.njit
def inverse_gaussian_log_density(y: float, lambda_: float) -> float:
    """Return ``log p(y) = -3/2*log(y) - lambda/2*(y - 1)^2/y``, for ``y > 0``."""
    return -1.5 * math.log(y) - 0.5 * lambda_ * (y - 1.0) * (y - 1.0) / y


@numba.njit
def inverse_gaussian_log_density_ratio(y: float, offset: float, r: float, lambda_: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``offset = y - r = 0``.

    The ratio is ``-3/2*log(y/r) - lambda/2*offset*(1 - 1/(r*y))``.

    Its 2nd term is ``-lambda/2`` times ``(y - 1)^2/y - (r - 1)^2/r``, written as a multiple of ``offset``: next to ``y
    = r``, the 2 quotients are nearly equal, and subtracting them would cancel their leading digits. `offset` is ``y -
    r``, which the caller computes with full precision there.
    """
    # offset/r/y divides by y last, so that a tiny y gives an infinite quotient, never a division by 0
    return -1.5 * log_position_ratio(y, offset, r) - 0.5 * lambda_ * (offset - offset / r / y)


@numba.njit
def inverse_gaussian_log_density_derivative(y: float, lambda_: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-3/(2*y) - lambda/2*(1 - 1/y^2)``."""
    return -1.5 / y - 0.5 * lambda_ * (1.0 - 1.0 / y / y)


@numba.njit
def inverse_gaussian_log_normalized_density(y: float, lambda_: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) + log(lambda)/2 - log(sqrt(2*pi))``, for ``y > 0``."""
    return inverse_gaussian_log_density(y, lambda_) + 0.5 * math.log(lambda_) - _LOG_SQRT_2PI


@numba.njit
def inverse_gaussian_density(y: float, lambda_: float) -> float:
    """Return the normalized density, for ``y > 0``."""
    return math.exp(inverse_gaussian_log_normalized_density(y, lambda_))


@numba.njit
def inverse_gaussian_cdf(y: float, lambda_: float) -> float:
    """Return the CDF ``Phi(z1) + exp(2*lambda)*Phi(-z2)``, for ``y > 0``.

    Both terms are positive, so their sum keeps its relative precision. The 2nd term is ``phi(z1)*M(z2)``, with ``M``
    the Mills ratio ``Phi(-z)/phi(z)``.
    """
    sqrt_lambda_over_y = math.sqrt(lambda_ / y)
    z1 = sqrt_lambda_over_y * (y - 1.0)
    z2 = sqrt_lambda_over_y * (y + 1.0)
    return normal_cdf(z1) + normal_density(z1) * normal_mills_ratio(z2)


@numba.njit
def inverse_gaussian_cdf_complement(y: float, lambda_: float) -> float:
    """Return ``1 - F(y) = Phi(-z1) - exp(2*lambda)*Phi(-z2)``, for ``y > 0``, with full precision where it is small.

    The complement is computed in 1 of 2 ways:

    - For ``y >= 1``, where it is at most 1/2, as ``phi(z1)*(M(z1) - M(z2))``, with ``M`` the Mills ratio
      ``Phi(-z)/phi(z)``, so that it keeps its relative precision far in the upper tail, where both of its terms
      underflow; there, the difference of the 2 Mills ratios loses about ``log2(y)`` bits.
    - For ``y < 1``, where the 1st term exceeds 1/2, by subtracting the 2 terms as they are.
    """
    sqrt_lambda_over_y = math.sqrt(lambda_ / y)
    z1 = sqrt_lambda_over_y * (y - 1.0)
    z2 = sqrt_lambda_over_y * (y + 1.0)
    if y >= 1.0:
        return normal_density(z1) * (normal_mills_ratio(z1) - normal_mills_ratio(z2))
    else:
        return normal_cdf_complement(z1) - normal_density(z1) * normal_mills_ratio(z2)


# `inverse_gaussian_cdf_difference(y, offset, r, lambda_)` returns ``F(y) - F(r)``, for ``y > 0``, with full precision
# also next to ``offset = y - r = 0``, as the module `cdf_difference` describes.
inverse_gaussian_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=inverse_gaussian_log_density_ratio,
    log_density_derivative=inverse_gaussian_log_density_derivative,
    density=inverse_gaussian_density,
    cdf=inverse_gaussian_cdf,
    cdf_complement=inverse_gaussian_cdf_complement,
)
