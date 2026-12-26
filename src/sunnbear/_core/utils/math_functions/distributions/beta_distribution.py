"""This module holds the log-density functions, the CDF and the CDF difference of the beta distribution.

The log-density functions use ``p(y) = y^(alpha - 1)*(1 - y)^(beta - 1)`` for ``0 < y < 1``, the density without its
normalizing constant ``1/B(alpha, beta)``. ``alpha`` and ``beta`` set the behavior at the lower and the upper end: a
pole where the parameter is below 1, a zero where it is above 1. The CDF is the regularized incomplete beta function.

Each function takes ``1 - y`` as an argument of its own, which the caller computes with full precision next to the upper
end.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio
from sunnbear._core.utils.math_functions.special_functions import log_beta, regularized_incomplete_beta

from .cdf_difference import SupportType, make_cdf_difference


@numba.njit
def beta_log_density(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return ``log p(y) = (alpha - 1)*log(y) + (beta - 1)*log(1 - y)``, for ``0 < y < 1``.

    `distance_to_upper_end` is ``1 - y``.
    """
    return (alpha - 1.0) * math.log(y) + (beta - 1.0) * math.log(distance_to_upper_end)


@numba.njit
def beta_log_density_ratio(
    y: float, distance_to_upper_end: float, offset: float, r: float, alpha: float, beta: float
) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``offset = y - r = 0``.

    The difference is ``(alpha - 1)*log(y/r) + (beta - 1)*log((1 - y)/(1 - r))``. `distance_to_upper_end` is ``1 - y``,
    and `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    return (alpha - 1.0) * log_position_ratio(y, offset, r) + (beta - 1.0) * log_position_ratio(
        distance_to_upper_end, -offset, 1.0 - r
    )


@numba.njit
def beta_log_density_derivative(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``(alpha - 1)/y - (beta - 1)/(1 - y)``.

    `distance_to_upper_end` is ``1 - y``.
    """
    return (alpha - 1.0) / y - (beta - 1.0) / distance_to_upper_end


@numba.njit
def beta_log_normalized_density(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return the log of the normalized density, ``log p(y) - log B(alpha, beta)``, for ``0 < y < 1``.

    It is finite also where the density itself underflows to 0. `distance_to_upper_end` is ``1 - y``.
    """
    return beta_log_density(y, distance_to_upper_end, alpha, beta) - log_beta(alpha, beta)


@numba.njit
def beta_density(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return the normalized density at ``0 < y < 1``; `distance_to_upper_end` is ``1 - y``."""
    return math.exp(beta_log_normalized_density(y, distance_to_upper_end, alpha, beta))


@numba.njit
def beta_cdf(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return the CDF ``I_y(alpha, beta)`` at ``0 <= y <= 1``.

    `distance_to_upper_end`, ``1 - y``, is unused: `make_cdf_difference` calls the density, CDF and CDF-complement
    functions of a `UNIT_INTERVAL` distribution with ``(y, distance_to_upper_end)``.
    """
    return regularized_incomplete_beta(alpha, beta, y)


@numba.njit
def beta_cdf_complement(y: float, distance_to_upper_end: float, alpha: float, beta: float) -> float:
    """Return ``1 - I_y(alpha, beta) = I_(1-y)(beta, alpha)`` at ``0 <= y <= 1``, from `distance_to_upper_end`.

    `distance_to_upper_end` is ``1 - y``. The complement keeps its relative precision where it is small, also next to
    the upper end, where ``1 - y`` is exact but ``y`` is rounded.
    """
    return regularized_incomplete_beta(beta, alpha, distance_to_upper_end)


# `_cdf_difference_inside_support(y, distance_to_upper_end, offset, r, alpha, beta)` returns ``F(y) - F(r)`` with full
# precision, also next to ``offset = y - r = 0``, as the module `cdf_difference` describes, for ``y`` and ``r`` inside
# ``(0, 1)``.
_cdf_difference_inside_support = make_cdf_difference(
    support_type=SupportType.UNIT_INTERVAL,
    log_density_ratio=beta_log_density_ratio,
    log_density_derivative=beta_log_density_derivative,
    density=beta_density,
    cdf=beta_cdf,
    cdf_complement=beta_cdf_complement,
)


@numba.njit
def beta_cdf_difference(
    y: float, distance_to_upper_end: float, offset: float, r: float, alpha: float, beta: float
) -> float:
    """Return ``F(y) - F(r)`` for ``0 < r < 1``, with full precision next to ``offset = y - r = 0``.

    Past a support end, ``F`` is 0 or 1. `distance_to_upper_end` is ``1 - y``, and `offset` is ``y - r``, which the
    caller computes with full precision next to ``y = r``.
    """
    if y <= 0.0:
        return -beta_cdf(r, 1.0 - r, alpha, beta)
    elif distance_to_upper_end <= 0.0:
        return beta_cdf_complement(r, 1.0 - r, alpha, beta)
    else:
        return _cdf_difference_inside_support(y, distance_to_upper_end, offset, r, alpha, beta)
