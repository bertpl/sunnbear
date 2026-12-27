"""This module holds the functions of the F distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = y^(nu1/2 - 1)*(1 + nu1*y/nu2)^(-(nu1 + nu2)/2)`` for ``y > 0``, the density
without its normalizing constant ``(nu1/nu2)^(nu1/2)/B(nu1/2, nu2/2)``, with ``nu1`` and ``nu2`` the degrees of freedom
of the numerator and the denominator: next to the support's end 0, ``p`` behaves as ``y^(nu1/2 - 1)``, a pole for
``nu1 < 2``, and its tail falls as ``y^(-nu2/2 - 1)``.

`f_distribution_density` is the normalized density, and `f_distribution_log_normalized_density` its logarithm.

The CDF is the regularized incomplete beta function ``I_z(nu1/2, nu2/2)`` at ``z = nu1*y/(nu1*y + nu2)``, and its
complement is ``I_(1 - z)(nu2/2, nu1/2)``, with ``1 - z`` computed as ``nu2/(nu1*y + nu2)``, so that it keeps full
precision in the upper tail.

The functions' names start with ``f_distribution_``, because a bare ``f_`` would read as the function ``f`` of a
formula.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio
from sunnbear._core.utils.math_functions.special_functions import regularized_incomplete_beta

from .cdf_difference import SupportType, make_cdf_difference


@numba.njit
def f_distribution_log_density(y: float, nu1: float, nu2: float) -> float:
    """Return ``log p(y) = (nu1/2 - 1)*log(y) - (nu1 + nu2)/2*log1p(nu1*y/nu2)``, for ``y > 0``."""
    return (0.5 * nu1 - 1.0) * math.log(y) - 0.5 * (nu1 + nu2) * math.log1p(nu1 * y / nu2)


@numba.njit
def f_distribution_log_density_ratio(y: float, offset: float, r: float, nu1: float, nu2: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``offset = y - r = 0``.

    The ratio is ``(nu1/2 - 1)*log(y/r) - (nu1 + nu2)/2*log1p(nu1*offset/(nu2 + nu1*r))``: the argument of ``log1p`` is
    ``(1 + nu1*y/nu2)/(1 + nu1*r/nu2) - 1``, written so that it keeps full precision next to ``y = r``. `offset` is
    ``y - r``, which the caller computes with full precision there.
    """
    return (0.5 * nu1 - 1.0) * log_position_ratio(y, offset, r) - 0.5 * (nu1 + nu2) * math.log1p(
        nu1 * offset / (nu2 + nu1 * r)
    )


@numba.njit
def f_distribution_log_density_derivative(y: float, nu1: float, nu2: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(nu1/2 - 1)/y - (nu1 + nu2)/2*nu1/(nu2 + nu1*y)``."""
    return (0.5 * nu1 - 1.0) / y - 0.5 * (nu1 + nu2) * nu1 / (nu2 + nu1 * y)


@numba.njit
def f_distribution_log_normalized_density(y: float, nu1: float, nu2: float) -> float:
    """Return the logarithm of the normalized density, for ``y > 0``."""
    log_beta = math.lgamma(0.5 * nu1) + math.lgamma(0.5 * nu2) - math.lgamma(0.5 * (nu1 + nu2))
    return f_distribution_log_density(y, nu1, nu2) + 0.5 * nu1 * math.log(nu1 / nu2) - log_beta


@numba.njit
def f_distribution_density(y: float, nu1: float, nu2: float) -> float:
    """Return the normalized density, for ``y > 0``."""
    return math.exp(f_distribution_log_normalized_density(y, nu1, nu2))


@numba.njit
def f_distribution_cdf(y: float, nu1: float, nu2: float) -> float:
    """Return the CDF ``I_z(nu1/2, nu2/2)``, with ``z = nu1*y/(nu1*y + nu2)``, for ``y >= 0``."""
    return regularized_incomplete_beta(0.5 * nu1, 0.5 * nu2, nu1 * y / (nu1 * y + nu2))


@numba.njit
def f_distribution_cdf_complement(y: float, nu1: float, nu2: float) -> float:
    """Return ``1 - F(y) = I_(1 - z)(nu2/2, nu1/2)``, for ``y >= 0``, with full precision also where it is small."""
    return regularized_incomplete_beta(0.5 * nu2, 0.5 * nu1, nu2 / (nu1 * y + nu2))


# `f_distribution_cdf_difference(y, offset, r, nu1, nu2)` returns ``F(y) - F(r)``, for ``y > 0``, with full precision
# also next to ``offset = y - r = 0``, as the module `cdf_difference` describes.
f_distribution_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=f_distribution_log_density_ratio,
    log_density_derivative=f_distribution_log_density_derivative,
    density=f_distribution_density,
    cdf=f_distribution_cdf,
    cdf_complement=f_distribution_cdf_complement,
)
