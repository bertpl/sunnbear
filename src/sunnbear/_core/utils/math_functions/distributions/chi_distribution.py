"""This module holds the functions of the chi distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = y^(k - 1)*exp(-y^2/2)`` for ``y > 0``, the density without its normalizing
constant ``1/(2^(k/2 - 1)*Gamma(k/2))``, with ``k`` the degrees of freedom: next to the support's end 0, ``p`` behaves
as ``y^(k - 1)``, and its tail is Gaussian.

`chi_density` is the normalized density, and `chi_log_normalized_density` its logarithm.

The CDF is the regularized incomplete gamma function ``P(k/2, y^2/2)``, and its complement ``Q(k/2, y^2/2)``.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio
from sunnbear._core.utils.math_functions.special_functions import (
    regularized_incomplete_gamma,
    regularized_incomplete_gamma_complement,
)

from .cdf_difference import SupportType, make_cdf_difference

_LOG_2 = math.log(2.0)


@numba.njit
def chi_log_density(y: float, k: float) -> float:
    """Return ``log p(y) = (k - 1)*log(y) - y^2/2``, for ``y > 0``."""
    return (k - 1.0) * math.log(y) - 0.5 * y * y


@numba.njit
def chi_log_density_ratio(y: float, offset: float, r: float, k: float) -> float:
    """Return ``log p(y) - log p(r) = (k - 1)*log(y/r) - offset*(2*r + offset)/2``, precise next to ``y = r``.

    `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return (k - 1.0) * log_position_ratio(y, offset, r) - 0.5 * offset * (2.0 * r + offset)


@numba.njit
def chi_log_density_derivative(y: float, k: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(k - 1)/y - y``."""
    return (k - 1.0) / y - y


@numba.njit
def chi_log_normalized_density(y: float, k: float) -> float:
    """Return the log of the normalized density, ``log p(y) - (k/2 - 1)*log(2) - log Gamma(k/2)``, for ``y > 0``."""
    return chi_log_density(y, k) - (0.5 * k - 1.0) * _LOG_2 - math.lgamma(0.5 * k)


@numba.njit
def chi_density(y: float, k: float) -> float:
    """Return the normalized density, for ``y > 0``."""
    return math.exp(chi_log_normalized_density(y, k))


@numba.njit
def chi_cdf(y: float, k: float) -> float:
    """Return the CDF ``P(k/2, y^2/2)``, for ``y >= 0``."""
    return regularized_incomplete_gamma(0.5 * k, 0.5 * y * y)


@numba.njit
def chi_cdf_complement(y: float, k: float) -> float:
    """Return ``1 - F(y) = Q(k/2, y^2/2)``, for ``y >= 0``, with full precision also where it is small."""
    return regularized_incomplete_gamma_complement(0.5 * k, 0.5 * y * y)


# `chi_cdf_difference(y, offset, r, k)` returns ``F(y) - F(r)``, for ``y > 0``, with full precision also next to
# ``offset = y - r = 0``, as the module `cdf_difference` describes.
chi_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=chi_log_density_ratio,
    log_density_derivative=chi_log_density_derivative,
    density=chi_density,
    cdf=chi_cdf,
    cdf_complement=chi_cdf_complement,
)
