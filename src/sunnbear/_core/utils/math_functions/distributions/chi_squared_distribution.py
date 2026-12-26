"""This module holds the functions of the chi-squared distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = y^(nu/2 - 1)*exp(-y/2)`` for ``y > 0``, the density without its normalizing
constant ``1/(2^(nu/2)*Gamma(nu/2))``, with ``nu`` the degrees of freedom: next to the support's end 0, ``p`` behaves as
``y^(nu/2 - 1)``, a pole for ``nu < 2``.

`chi_squared_density` is the normalized density, and `chi_squared_log_normalized_density` its logarithm.

The CDF is the regularized incomplete gamma function ``P(nu/2, y/2)``, and its complement ``Q(nu/2, y/2)``.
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
def chi_squared_log_density(y: float, nu: float) -> float:
    """Return ``log p(y) = (nu/2 - 1)*log(y) - y/2``, for ``y > 0``."""
    return (0.5 * nu - 1.0) * math.log(y) - 0.5 * y


@numba.njit
def chi_squared_log_density_ratio(y: float, offset: float, r: float, nu: float) -> float:
    """Return ``log p(y) - log p(r) = (nu/2 - 1)*log(y/r) - offset/2``, with full precision next to ``y = r``.

    `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return (0.5 * nu - 1.0) * log_position_ratio(y, offset, r) - 0.5 * offset


@numba.njit
def chi_squared_log_density_derivative(y: float, nu: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(nu/2 - 1)/y - 1/2``."""
    return (0.5 * nu - 1.0) / y - 0.5


@numba.njit
def chi_squared_log_normalized_density(y: float, nu: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) - (nu/2)*log(2) - log Gamma(nu/2)``, for ``y > 0``."""
    return chi_squared_log_density(y, nu) - 0.5 * nu * _LOG_2 - math.lgamma(0.5 * nu)


@numba.njit
def chi_squared_density(y: float, nu: float) -> float:
    """Return the normalized density, for ``y > 0``."""
    return math.exp(chi_squared_log_normalized_density(y, nu))


@numba.njit
def chi_squared_cdf(y: float, nu: float) -> float:
    """Return the CDF ``P(nu/2, y/2)``, for ``y >= 0``."""
    return regularized_incomplete_gamma(0.5 * nu, 0.5 * y)


@numba.njit
def chi_squared_cdf_complement(y: float, nu: float) -> float:
    """Return ``1 - F(y) = Q(nu/2, y/2)``, for ``y >= 0``, with full precision also where it is small."""
    return regularized_incomplete_gamma_complement(0.5 * nu, 0.5 * y)


# `chi_squared_cdf_difference(y, offset, r, nu)` returns ``F(y) - F(r)``, for ``y > 0``, with full precision also next
# to ``offset = y - r = 0``, as the module `cdf_difference` describes.
chi_squared_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=chi_squared_log_density_ratio,
    log_density_derivative=chi_squared_log_density_derivative,
    density=chi_squared_density,
    cdf=chi_squared_cdf,
    cdf_complement=chi_squared_cdf_complement,
)
