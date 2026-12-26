"""This module holds the functions of the inverse gamma distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = y^(-alpha - 1)*exp(-1/y)`` for ``y > 0``, the density without its normalizing
constant ``1/Gamma(alpha)``, with ``alpha`` the shape: the tail falls as ``y^(-alpha - 1)``, and the mode lies at
``1/(alpha + 1)``. ``p`` is flat to all orders at the support's end 0.

`inverse_gamma_density` is the normalized density, and `inverse_gamma_log_normalized_density` its logarithm.

The CDF is the regularized upper incomplete gamma function ``Q(alpha, 1/y)``, and its complement ``P(alpha, 1/y)``.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio
from sunnbear._core.utils.math_functions.special_functions import (
    regularized_incomplete_gamma,
    regularized_incomplete_gamma_complement,
)

from .cdf_difference import SupportType, make_cdf_difference


@numba.njit
def inverse_gamma_log_density(y: float, alpha: float) -> float:
    """Return ``log p(y) = -(alpha + 1)*log(y) - 1/y``, for ``y > 0``."""
    return -(alpha + 1.0) * math.log(y) - 1.0 / y


@numba.njit
def inverse_gamma_log_density_ratio(y: float, offset: float, r: float, alpha: float) -> float:
    """Return ``log p(y) - log p(r) = -(alpha + 1)*log(y/r) + offset/(r*y)``, with full precision next to ``y = r``.

    The 2nd term is ``1/r - 1/y``. `offset` is ``y - r``, which the caller computes with full precision next to ``y =
    r``.
    """
    # offset/r/y divides by y last, so that a tiny y gives an infinite quotient, never a division by 0
    return -(alpha + 1.0) * log_position_ratio(y, offset, r) + offset / r / y


@numba.njit
def inverse_gamma_log_density_derivative(y: float, alpha: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(1/y - (alpha + 1))/y``."""
    return (1.0 / y - (alpha + 1.0)) / y


@numba.njit
def inverse_gamma_log_normalized_density(y: float, alpha: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) - log Gamma(alpha)``, for ``y > 0``."""
    return inverse_gamma_log_density(y, alpha) - math.lgamma(alpha)


@numba.njit
def inverse_gamma_density(y: float, alpha: float) -> float:
    """Return the normalized density ``p(y)/Gamma(alpha)``, for ``y > 0``."""
    return math.exp(inverse_gamma_log_normalized_density(y, alpha))


@numba.njit
def inverse_gamma_cdf(y: float, alpha: float) -> float:
    """Return the CDF ``Q(alpha, 1/y)``, for ``y > 0``."""
    return regularized_incomplete_gamma_complement(alpha, 1.0 / y)


@numba.njit
def inverse_gamma_cdf_complement(y: float, alpha: float) -> float:
    """Return ``1 - F(y) = P(alpha, 1/y)``, for ``y > 0``, with full precision also where it is small."""
    return regularized_incomplete_gamma(alpha, 1.0 / y)


# `inverse_gamma_cdf_difference(y, offset, r, alpha)` returns ``F(y) - F(r)``, for ``y > 0``, with full precision also
# next to ``offset = y - r = 0``, as the module `cdf_difference` describes.
inverse_gamma_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=inverse_gamma_log_density_ratio,
    log_density_derivative=inverse_gamma_log_density_derivative,
    density=inverse_gamma_density,
    cdf=inverse_gamma_cdf,
    cdf_complement=inverse_gamma_cdf_complement,
)
