"""This module holds the functions of the log-logistic distribution: its log-density, its CDF and the CDF's difference.

The log-density functions use ``p(y) = y^(beta - 1)/(1 + y^beta)^2`` for ``y > 0``, the density without its
normalizing constant ``beta``, with ``beta`` the shape: ``p`` behaves as ``y^(beta - 1)`` next to the support's end 0, a
pole for ``beta < 1``, and as ``y^(-beta - 1)`` in its tail. ``log(1 + y^beta)`` is softplus of ``beta*log(y)``.

`log_logistic_log_normalized_density` is the logarithm of the normalized density.

The CDF is ``y^beta/(1 + y^beta)``, the logistic function of ``beta*log(y)``. The CDF's difference is therefore a
difference of 2 values of the logistic function; `log_logistic_cdf_difference` computes it by an exact identity as a
product, and each factor keeps its relative precision.
"""

import math

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log_position_ratio

from .logistic_distribution import logistic, softplus, softplus_difference


@numba.njit
def log_logistic_log_density(y: float, beta: float) -> float:
    """Return ``log p(y) = (beta - 1)*log(y) - 2*softplus(beta*log(y))``, for ``y > 0``."""
    log_y = math.log(y)
    return (beta - 1.0) * log_y - 2.0 * softplus(beta * log_y)


@numba.njit
def log_logistic_log_density_ratio(y: float, offset: float, r: float, beta: float) -> float:
    """Return ``log p(y) - log p(r)``, with full precision next to ``offset = y - r = 0``.

    With ``v = log(y/r)``, the ratio is ``(beta - 1)*v - 2*(softplus(beta*log(r) + beta*v) - softplus(beta*log(r)))``;
    `softplus_difference` gives the difference of the 2 values of softplus with full precision next to ``y = r``.
    `offset` is ``y - r``, which the caller computes with full precision there.
    """
    log_y_over_r = log_position_ratio(y, offset, r)
    if beta * log_y_over_r <= 1.0:
        softplus_change = softplus_difference(beta * math.log(r), beta * log_y_over_r)
    else:
        # expm1(beta*log_y_over_r) in softplus_difference can overflow here; this far from the root, the plain
        # subtraction loses at most about 8 bits within the ranges of beta and r that the log-logistic density formula
        # generates
        softplus_change = softplus(beta * math.log(y)) - softplus(beta * math.log(r))
    return (beta - 1.0) * log_y_over_r - 2.0 * softplus_change


@numba.njit
def log_logistic_log_density_derivative(y: float, beta: float) -> float:
    """Return the derivative of ``log p`` at `y`, ``((beta - 1) - 2*beta*logistic(beta*log(y)))/y``."""
    return ((beta - 1.0) - 2.0 * beta * logistic(beta * math.log(y))) / y


@numba.njit
def log_logistic_log_normalized_density(y: float, beta: float) -> float:
    """Return the logarithm of the normalized density, ``log p(y) + log(beta)``, for ``y > 0``."""
    return log_logistic_log_density(y, beta) + math.log(beta)


@numba.njit
def log_logistic_cdf(y: float, beta: float) -> float:
    """Return the CDF ``logistic(beta*log(y))``, for ``y > 0``."""
    return logistic(beta * math.log(y))


@numba.njit
def log_logistic_cdf_complement(y: float, beta: float) -> float:
    """Return ``1 - F(y) = logistic(-beta*log(y))``, for ``y > 0``, with full precision also where it is small."""
    return logistic(-beta * math.log(y))


@numba.njit
def log_logistic_cdf_difference(y: float, offset: float, r: float, beta: float) -> float:
    """Return ``F(y) - F(r)``, for ``y > 0``, with full precision also next to ``offset = y - r = 0``.

    With ``s`` the logistic function, ``a = beta*log(r)`` and ``d = beta*log(y/r)``, the difference ``s(a + d) - s(a)``
    is the product ``-expm1(-d)*s(a + d)*s(-a)`` for ``d >= 0``, and ``expm1(d)*s(a)*s(-(a + d))`` for ``d < 0``.

    No factor subtracts 2 nearly equal values, and the factor with ``expm1`` stays between -1 and 1, so it never
    overflows. `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.
    """
    a = beta * math.log(r)
    d = beta * log_position_ratio(y, offset, r)
    if d >= 0.0:
        return -math.expm1(-d) * logistic(a + d) * logistic(-a)
    else:
        return math.expm1(d) * logistic(a) * logistic(-(a + d))
