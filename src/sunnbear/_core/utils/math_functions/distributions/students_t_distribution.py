"""This module holds the log-density functions, the density and the CDF of the Student's t distribution.

The log-density functions use ``p(y) = (1 + y^2/nu)^(-(nu + 1)/2)``, the density without its normalizing constant, with
``nu`` the degrees of freedom: its tails fall as ``|y|^(-nu - 1)``. `students_t_density` is the normalized density, and
`students_t_log_normalized_density` its logarithm.

The CDF comes from the regularized incomplete beta function ``I``: the probability beyond ``|y|`` on 1 side is
``I_z(nu/2, 1/2)/2``, with ``z = nu/(nu + y^2)``.
"""

import math

import numba

from sunnbear._core.utils.math_functions.special_functions import (
    regularized_incomplete_beta,
    regularized_incomplete_beta_complement,
)

from .cdf_difference import SupportType, make_cdf_difference


@numba.njit
def students_t_log_density(y: float, nu: float) -> float:
    """Return ``log p(y) = -(nu + 1)/2*log1p(y^2/nu)``."""
    return -0.5 * (nu + 1.0) * math.log1p(y * y / nu)


@numba.njit
def students_t_log_density_ratio(u: float, r: float, nu: float) -> float:
    """Return ``log p(r + u) - log p(r)``, with full precision next to ``u = 0``.

    The difference is ``-(nu + 1)/2*log1p(u*(2*r + u)/(nu + r^2))``.
    """
    return -0.5 * (nu + 1.0) * math.log1p(u * (2.0 * r + u) / (nu + r * r))


@numba.njit
def students_t_log_density_derivative(y: float, nu: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``-(nu + 1)*y/(nu + y^2)``."""
    return -(nu + 1.0) * y / (nu + y * y)


@numba.njit
def students_t_log_normalized_density(y: float, nu: float) -> float:
    """Return the log of the normalized density, ``log p(y) + log(Gamma((nu + 1)/2)/(sqrt(nu*pi)*Gamma(nu/2)))``."""
    log_normalizing_constant = math.lgamma(0.5 * (nu + 1.0)) - math.lgamma(0.5 * nu) - 0.5 * math.log(nu * math.pi)
    return students_t_log_density(y, nu) + log_normalizing_constant


@numba.njit
def students_t_density(y: float, nu: float) -> float:
    """Return the normalized density of the Student's t distribution."""
    return math.exp(students_t_log_normalized_density(y, nu))


@numba.njit
def students_t_cdf(y: float, nu: float) -> float:
    """Return the CDF ``F(y)``, with full precision also where it is small, far in the left tail."""
    probability_beyond_abs_y = _probability_beyond_abs_y(y, nu)
    if y <= 0.0:
        return probability_beyond_abs_y
    else:
        return 1.0 - probability_beyond_abs_y


@numba.njit
def students_t_cdf_complement(y: float, nu: float) -> float:
    """Return ``1 - F(y) = F(-y)``, with full precision also where it is small."""
    return students_t_cdf(-y, nu)


@numba.njit
def students_t_cdf_difference(u: float, r: float, nu: float) -> float:
    """Return ``F(r + u) - F(r)`` with full precision, also next to ``u = 0``.

    The module `cdf_difference` measures the derivative of ``log p`` at the 2 ends of the interval from ``r`` to
    ``r + u``, to decide whether its quadrature is accurate, which assumes that the derivative is largest in magnitude
    at an end.

    The derivative of Student's t log-density peaks in magnitude at ``y = sqrt(nu)`` and ``-sqrt(nu)``, so the
    function splits the interval at each of ``-sqrt(nu)`` and ``sqrt(nu)`` that lies inside it, and adds the CDF
    differences of the pieces, which all have the sign of ``u``.
    """
    derivative_peak = math.sqrt(nu)
    if u > 0.0:
        derivative_peaks_in_order = (-derivative_peak, derivative_peak)
    else:
        derivative_peaks_in_order = (derivative_peak, -derivative_peak)
    y = r + u
    start = r
    total = 0.0
    for split in derivative_peaks_in_order:
        if min(start, y) < split < max(start, y):
            total += _cdf_difference_without_derivative_peak(split - start, start, nu)
            start = split
    # u - (start - r) keeps the precision of u where the interval holds no split
    return total + _cdf_difference_without_derivative_peak(u - (start - r), start, nu)


# ==================================================================================================
#  Helpers
# ==================================================================================================
# `_cdf_difference_without_derivative_peak(u, r, nu)` returns ``F(r + u) - F(r)`` as the module
# `cdf_difference` describes, for an interval that holds neither ``-sqrt(nu)`` nor ``sqrt(nu)``.
_cdf_difference_without_derivative_peak = make_cdf_difference(
    support_type=SupportType.WHOLE_LINE,
    log_density_ratio=students_t_log_density_ratio,
    log_density_derivative=students_t_log_density_derivative,
    density=students_t_density,
    cdf=students_t_cdf,
    cdf_complement=students_t_cdf_complement,
)


@numba.njit
def _probability_beyond_abs_y(y: float, nu: float) -> float:
    """Return the probability beyond ``|y|`` on 1 side, ``I_z(nu/2, 1/2)/2`` with ``z = nu/(nu + y^2)``.

    Next to ``y = 0``, ``z`` is close to 1, and rounding ``z`` would lose the precision of ``1 - z``; where ``1 - z``
    lies below 1/2, the function computes ``1 - I_(1 - z)(1/2, nu/2)`` instead, from ``1 - z = y^2/(nu + y^2)`` itself.
    """
    y_squared = y * y
    one_minus_z = y_squared / (nu + y_squared)
    if one_minus_z < 0.5:
        return 0.5 * regularized_incomplete_beta_complement(0.5, 0.5 * nu, one_minus_z)
    else:
        return 0.5 * regularized_incomplete_beta(0.5 * nu, 0.5, nu / (nu + y_squared))
