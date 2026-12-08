"""This module holds the log-density functions, the density and the CDF of the skew normal distribution.

The log-density functions use ``p(y) = exp(-y^2/2)*Phi(alpha*y)``, the density without its normalizing constant
``2/sqrt(2*pi)``, with ``Phi`` and ``phi`` the CDF and the density of the standard normal distribution, and ``alpha``
the skewness: the normal density at 0, the half-normal density as it grows. `skew_normal_density` is the normalized
density, and `skew_normal_log_normalized_density` its logarithm.

The CDF is ``F(y) = Phi(y) - 2*T(y, alpha)``, with ``T`` Owen's T function. For ``alpha > 0``, the left tail falls
faster than the normal one, and there the 2 terms of that form nearly cancel: at ``y = -5`` and ``alpha = 1``, ``F(y)``
is ``Phi(-5)^2``, 7 orders of magnitude below either term. Left of 0, the CDF therefore comes from an integral of
positive terms, which `weighted_mills_ratio` computes: with ``A = 1 + alpha^2``,

    F(y) = 1/(pi*sqrt(A)) * integral of exp(-t^2/2)*M(alpha*t/sqrt(A)) over t from sqrt(A)*|y| to infinity,

with ``M`` the Mills ratio. It follows from ``F(y) = 2*integral of phi(t)*Phi(alpha*t)`` up to ``y``, with
``Phi(alpha*t) = phi(alpha*t)*M(alpha*|t|)`` for ``t < 0``, and the change of variable from ``|t|`` to
``sqrt(A)*|t|``. A negative ``alpha`` mirrors the distribution: ``F(y, alpha) = 1 - F(-y, -alpha)``.
"""

import math

import numba

from .cdf_difference import SupportType, make_cdf_difference
from .normal_distribution import (
    normal_cdf,
    normal_cdf_complement,
    normal_log_cdf,
    normal_log_cdf_derivative,
    normal_log_cdf_ratio,
    normal_mills_ratio,
)
from .owens_t_function import owens_t
from .weighted_mills_ratio import weighted_mills_ratio

# This is the logarithm of the normalizing constant 2/sqrt(2*pi).
_LOG_NORMALIZING_CONSTANT = 0.5 * math.log(2.0 / math.pi)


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
    return -0.5 * u * (2.0 * r + u) + normal_log_cdf_ratio(alpha * u, alpha * r)


@numba.njit
def skew_normal_log_density_derivative(y: float, alpha: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-y + alpha*phi(alpha*y)/Phi(alpha*y)``."""
    return -y + alpha * normal_log_cdf_derivative(alpha * y)


@numba.njit
def skew_normal_log_normalized_density(y: float, alpha: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) + log(2/sqrt(2*pi))``."""
    return skew_normal_log_density(y, alpha) + _LOG_NORMALIZING_CONSTANT


@numba.njit
def skew_normal_density(y: float, alpha: float) -> float:
    """Return the normalized density of the skew normal distribution, ``2*phi(y)*Phi(alpha*y)``."""
    return math.exp(skew_normal_log_normalized_density(y, alpha))


@numba.njit
def skew_normal_cdf(y: float, alpha: float) -> float:
    """Return the CDF ``F(y)``, with full precision also where it is small, in either tail."""
    if alpha >= 0.0:
        return _cdf_for_nonnegative_alpha(y, alpha)
    else:
        return _cdf_complement_for_nonnegative_alpha(-y, -alpha)


@numba.njit
def skew_normal_cdf_complement(y: float, alpha: float) -> float:
    """Return ``1 - F(y)``, with full precision also where it is small, in either tail."""
    if alpha >= 0.0:
        return _cdf_complement_for_nonnegative_alpha(y, alpha)
    else:
        return _cdf_for_nonnegative_alpha(-y, -alpha)


# `skew_normal_cdf_difference(u, r, alpha)` returns ``F(r + u) - F(r)`` with full precision, also next to ``u = 0``, as
# the module `cdf_difference` describes.
skew_normal_cdf_difference = make_cdf_difference(
    support_type=SupportType.WHOLE_LINE,
    log_density_ratio=skew_normal_log_density_ratio,
    log_density_derivative=skew_normal_log_density_derivative,
    density=skew_normal_density,
    cdf=skew_normal_cdf,
    cdf_complement=skew_normal_cdf_complement,
)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _cdf_for_nonnegative_alpha(y: float, alpha: float) -> float:
    """Return ``F(y)`` for ``alpha >= 0``: left of 0 from the integral of the module docstring, else from Owen's T.

    Right of 0, ``F(y)`` is at least ``F(0) = 1/2 - arctan(alpha)/pi``, so ``Phi(y) - 2*T(y, alpha)`` cancels by at
    most the factor ``Phi(y)/F(0)``.
    """
    if y < 0.0:
        a = 1.0 + alpha * alpha
        sqrt_a = math.sqrt(a)
        z = sqrt_a * -y
        weighted_integral = weighted_mills_ratio(_mills_ratio_at_scaled_position, z, (alpha / sqrt_a, z))
        return math.exp(-0.5 * a * y * y) / (math.pi * sqrt_a) * weighted_integral
    else:
        return normal_cdf(y) - 2.0 * owens_t(y, alpha)


@numba.njit
def _cdf_complement_for_nonnegative_alpha(y: float, alpha: float) -> float:
    """Return ``1 - F(y)`` for ``alpha >= 0``: right of 0 as ``1 - Phi(y) + 2*T(y, alpha)``, a sum of 2 positive terms.

    Left of 0, ``1 - F(y)`` lies above 1/2, and ``F(y)`` is subtracted from 1.
    """
    if y < 0.0:
        return 1.0 - _cdf_for_nonnegative_alpha(y, alpha)
    else:
        return normal_cdf_complement(y) + 2.0 * owens_t(y, alpha)


@numba.njit
def _mills_ratio_at_scaled_position(s: float, scale: float, z: float) -> float:
    """Return ``M(scale*(z + s))``, the weight of the integral of the module docstring at the offset `s` from `z`."""
    return normal_mills_ratio(scale * (z + s))
