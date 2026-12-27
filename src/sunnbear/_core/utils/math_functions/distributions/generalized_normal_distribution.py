"""This module holds the log-density functions and the CDF difference of the generalized normal distribution.

The log-density functions use ``p(y) = exp(-|y|^beta)``, the density without its normalizing constant
``beta/(2*Gamma(1/beta))``, with ``beta`` the exponent:

- a cusp below 1;
- the Laplace density at 1;
- the normal density at 2;
- a flat top as it grows.

`generalized_normal_log_normalized_density` is the logarithm of the normalized density.

The CDF difference works with the distribution of ``|Y|``, with ``Y`` a generalized normal variable, whose support is
the positive half-line: its CDF is
``G(t) = P(1/beta, t^beta)``, with ``P`` the regularized lower incomplete gamma function, and the CDF of ``Y`` is
``1/2 + sign(y)*G(|y|)/2``.
"""

import math
import sys

import numba

from sunnbear._core.utils.math_functions.elementary_functions import abs_value_difference, sign
from sunnbear._core.utils.math_functions.special_functions import (
    regularized_incomplete_gamma,
    regularized_incomplete_gamma_complement,
)

from .cdf_difference import SupportType, make_cdf_difference

# Where ``beta*log|y|`` exceeds this value, ``|y|^beta`` overflows.
_LOG_LARGEST_FLOAT = math.log(sys.float_info.max)

# Where the exponent ``beta*log1p(delta/|r|)`` reaches this value, with ``delta = |r + offset| - |r|``, ``|r +
# offset|^beta`` is more than e times ``|r|^beta``: `generalized_normal_log_density_ratio` then subtracts the 2
# log-densities, which differ enough to lose no precision, and never calls ``expm1`` with an exponent that could
# overflow.
_HIGHEST_EXPONENT_OF_EXPM1_FORM = 1.0

# Below this t^beta, P(1/beta, t^beta) equals its leading term t/Gamma(1 + 1/beta) to within a relative error of about
# t^beta, which lies below float64's precision.
_HIGHEST_POWER_OF_LEADING_TERM_FORM = 2.0**-60


@numba.njit
def generalized_normal_log_density(y: float, beta: float) -> float:
    """Return ``log p(y) = -|y|^beta``, or minus infinity where the power overflows.

    The function checks for the overflow itself, because without numba's compilation, Python's power raises there.
    """
    t = abs(y)
    if t > 0.0 and beta * math.log(t) > _LOG_LARGEST_FLOAT:
        return -math.inf
    else:
        return -(t**beta)


@numba.njit
def generalized_normal_log_density_ratio(offset: float, r: float, beta: float) -> float:
    """Return ``log p(r + offset) - log p(r)``, with full precision next to ``offset = 0``, for ``r != 0``.

    With ``delta = |r + offset| - |r|`` from `abs_value_difference`, the ratio is
    ``-|r|^beta*expm1(beta*log1p(delta/|r|))``; at the mode, where ``delta/|r| = -1``, it is ``|r|^beta``. Where ``|r +
    offset|^beta`` exceeds ``e*|r|^beta``, the ratio is the difference of the 2 log-densities.
    """
    log_density_at_root = generalized_normal_log_density(r, beta)
    relative_change = abs_value_difference(r, offset) / abs(r)
    if relative_change <= -1.0:
        return -log_density_at_root  # r + offset = 0, the mode
    elif beta * math.log1p(relative_change) < _HIGHEST_EXPONENT_OF_EXPM1_FORM:
        return log_density_at_root * math.expm1(beta * math.log1p(relative_change))
    else:
        return generalized_normal_log_density(r + offset, beta) - log_density_at_root


@numba.njit
def generalized_normal_log_density_derivative(y: float, beta: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-beta*sign(y)*|y|^(beta - 1)``.

    At the mode ``y = 0`` the function returns 0, the derivative for ``beta > 1``; for ``beta <= 1`` the derivative does
    not exist there. Where the power overflows, the function returns an infinity.
    """
    t = abs(y)
    if t == 0.0:
        return 0.0
    else:
        log_magnitude = math.log(beta) + (beta - 1.0) * math.log(t)
        if log_magnitude > _LOG_LARGEST_FLOAT:
            return -sign(y) * math.inf
        else:
            return -sign(y) * math.exp(log_magnitude)


@numba.njit
def generalized_normal_log_normalized_density(y: float, beta: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) + log(beta/2) - log(Gamma(1/beta))``."""
    return generalized_normal_log_density(y, beta) + math.log(0.5 * beta) - math.lgamma(1.0 / beta)


@numba.njit
def generalized_normal_cdf_difference(offset: float, r: float, beta: float) -> float:
    """Return ``F(r + offset) - F(r)`` with full precision, also next to ``offset = 0``.

    With ``y = r + offset`` on the same side of the mode 0 as ``r``, the difference is ``(G(|y|) - G(|r|))/2`` with the
    sign of ``r``.

    `_folded_cdf_difference` computes that difference as the module `cdf_difference` describes, with an integral in
    the logarithm of the distance to the mode, so the cusp of the density at the mode, for ``beta < 1``, never lies
    inside the integral.

    Where the mode lies between ``r`` and ``y``, the difference is the sum of the 2 parts on either side of the mode,
    ``(sign(y)*G(|y|) - sign(r)*G(|r|))/2``, whose 2 terms have the same sign.
    """
    y = r + offset
    if r <= 0.0 <= y or y <= 0.0 <= r:
        return 0.5 * (sign(y) * _folded_cdf(abs(y), beta) - sign(r) * _folded_cdf(abs(r), beta))
    elif r > 0.0:
        return 0.5 * _folded_cdf_difference(y, offset, r, beta)
    else:
        return -0.5 * _folded_cdf_difference(-y, -offset, -r, beta)


# ==================================================================================================
#  The folded distribution, of |Y|, for the CDF difference
# ==================================================================================================
@numba.njit
def _folded_log_density_ratio(t: float, offset: float, r: float, beta: float) -> float:
    """Return ``log p(t) - log p(r)`` for ``|Y|``, with the arguments ``(t, offset, r)`` of the positive half-line."""
    return generalized_normal_log_density_ratio(offset, r, beta)


@numba.njit
def _folded_density(t: float, beta: float) -> float:
    """Return the normalized density of ``|Y|`` at ``t >= 0``, twice that of ``Y``."""
    return 2.0 * math.exp(generalized_normal_log_normalized_density(t, beta))


@numba.njit
def _folded_cdf(t: float, beta: float) -> float:
    """Return the CDF of ``|Y|``, ``G(t) = P(1/beta, t^beta)``, with full precision also where it is small.

    ``t^beta`` is ``-log p(t)``, which is infinite where the power overflows. Below ``t^beta =
    _HIGHEST_POWER_OF_LEADING_TERM_FORM``, the function returns the leading term of ``P``'s power series,
    ``t/Gamma(1 + 1/beta)``, computed from ``t`` itself: for a large ``beta``, ``t^beta`` underflows to 0, or to a
    subnormal number with few bits, long before ``t`` does.
    """
    power = -generalized_normal_log_density(t, beta)
    if power < _HIGHEST_POWER_OF_LEADING_TERM_FORM:
        return t * math.exp(-math.lgamma(1.0 + 1.0 / beta))
    else:
        return regularized_incomplete_gamma(1.0 / beta, power)


@numba.njit
def _folded_cdf_complement(t: float, beta: float) -> float:
    """Return ``1 - G(t)`` for ``|Y|``, with full precision also where it is small."""
    return regularized_incomplete_gamma_complement(1.0 / beta, -generalized_normal_log_density(t, beta))


_folded_cdf_difference = make_cdf_difference(
    support_type=SupportType.POSITIVE_HALF_LINE,
    log_density_ratio=_folded_log_density_ratio,
    log_density_derivative=generalized_normal_log_density_derivative,
    density=_folded_density,
    cdf=_folded_cdf,
    cdf_complement=_folded_cdf_complement,
)
