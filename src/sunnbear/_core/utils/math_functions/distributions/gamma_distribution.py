"""This module holds the functions of the gamma distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = y^(k - 1)*exp(-y)`` for ``y > 0``, the density without its normalizing constant
``1/Gamma(k)``, with ``k`` the shape: next to the support's end 0, ``p`` behaves as ``y^(k - 1)``, a pole for ``k < 1``.

`gamma_density` is the normalized density, and `gamma_log_normalized_density` its logarithm.

The CDF is the regularized incomplete gamma function ``P(k, y)``, and its complement ``Q(k, y)``.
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
def gamma_log_density(y: float, k: float) -> float:
    """Return ``log p(y) = (k - 1)*log(y) - y``, for ``y > 0``."""
    return (k - 1.0) * math.log(y) - y


@numba.njit
def gamma_log_density_ratio(y: float, offset: float, r: float, k: float) -> float:
    """Return ``log p(y) - log p(r) = (k - 1)*log(y/r) - offset``, with full precision next to ``offset = y - r = 0``.

    `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return (k - 1.0) * log_position_ratio(y, offset, r) - offset


@numba.njit
def gamma_log_density_derivative(y: float, k: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(k - 1)/y - 1``."""
    return (k - 1.0) / y - 1.0


@numba.njit
def gamma_log_normalized_density(y: float, k: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) - log Gamma(k)``, for ``y > 0``."""
    return gamma_log_density(y, k) - math.lgamma(k)


@numba.njit
def gamma_density(y: float, k: float) -> float:
    """Return the normalized density ``p(y)/Gamma(k)``, for ``y > 0``."""
    return math.exp(gamma_log_normalized_density(y, k))


@numba.njit
def gamma_cdf(y: float, k: float) -> float:
    """Return the CDF ``P(k, y)``, for ``y >= 0``."""
    return regularized_incomplete_gamma(k, y)


@numba.njit
def gamma_cdf_complement(y: float, k: float) -> float:
    """Return ``1 - P(k, y) = Q(k, y)``, for ``y >= 0``, with full precision also where it is small."""
    return regularized_incomplete_gamma_complement(k, y)


# `gamma_cdf_difference(y, offset, r, k)` returns ``F(y) - F(r)``, for ``y > 0``, with full precision also next to
# ``offset = y - r = 0``, as the module `cdf_difference` describes.
gamma_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=gamma_log_density_ratio,
    log_density_derivative=gamma_log_density_derivative,
    density=gamma_density,
    cdf=gamma_cdf,
    cdf_complement=gamma_cdf_complement,
)
