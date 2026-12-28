"""This module holds the Hardy Z function for ``t`` from 50 on, by the Riemann-Siegel formula.

With ``a = sqrt(t/(2*pi))``, ``N`` the integer part of ``a``, and ``p = 1 - 2*(a - N)``, the formula is::

    Z(t) = 2*(sum over n from 1 to N of cos(theta(t) - t*ln(n))/sqrt(n))
           + (-1)^(N - 1)*2/sqrt(a)*Re(exp(i*theta_remainder(t)) * (sum over k of C_k(p)/a^k))

The term with the factor ``(-1)^(N - 1)`` is the correction. ``theta_remainder`` is the remainder of
`riemann_siegel_theta_and_remainder`, and `riemann_siegel_coefficients` holds the functions ``C_k``.
"""

# The arrangement of the formula in `hardy_z_minus_level_by_riemann_siegel` and `_correction` follows mpmath's functions
# `Rzeta_set` and `z_half` in `mpmath/functions/rszeta.py`, which is Python code under the BSD 3-Clause license,
# (c) 2005-2026 Fredrik Johansson and mpmath contributors. THIRD_PARTY_NOTICES.md holds its copyright and license
# notice.

import math

import numba
import numpy as np

from sunnbear._core.utils.double_double import (
    DD_PI,
    DD_TWO_PI,
    DoubleDouble,
    cosine_and_sine_of_double_double,
    dd_add,
    dd_add_float,
    dd_div,
    dd_mul,
    dd_sin_pi,
    dd_sqrt,
    dd_sub,
    two_sum,
)

from .logarithms_of_integers import dd_log_of_integer
from .riemann_siegel_coefficients import RIEMANN_SIEGEL_COEFFICIENTS
from .riemann_siegel_theta import riemann_siegel_theta_and_remainder

# `RIEMANN_SIEGEL_COEFFICIENTS` holds enough terms from this t on.
LOWEST_T_OF_RIEMANN_SIEGEL_FORMULA = 50.0
# Where the formula with float64 cosines gives an ``|Z(t) - level|`` below this value, the cosines are computed again as
# double-doubles.
_LOWEST_ABS_VALUE_WITH_FLOAT64_COSINES = 1e-3
# The sum over k ends at the first C_k(p)/a^k that is certain to be below this value.
_TOLERANCE = 1e-19
# These are upper bounds of ``|C_k(p)|`` for p in [-1, 1].
_UPPER_BOUNDS_OF_C = np.array([np.abs(row).sum() for row in RIEMANN_SIEGEL_COEFFICIENTS])


@numba.njit
def hardy_z_minus_level_by_riemann_siegel(t: DoubleDouble, level: float) -> float:
    """Return ``Z(t) - level`` for ``t >= 50``.

    The absolute error is about 1e-15. Where the result is below `_LOWEST_ABS_VALUE_WITH_FLOAT64_COSINES` in magnitude,
    the error is at most about 1e-16, because the function then computes the cosines of the sum again as double-doubles,
    which takes up to 10 times as long.

    The correction is a float64 in both cases, because it is below 1, so its rounding error is only about 1e-16.
    """
    theta, theta_remainder = riemann_siegel_theta_and_remainder(t)
    a = dd_sqrt(dd_div(t, DD_TWO_PI))
    n_terms = math.floor(a.hi)
    correction_minus_level = two_sum(_correction(a, n_terms, theta_remainder), -level)
    cosine_sum = _sum_of_cosines(t, theta, n_terms, has_double_double_cosines=False)
    value = dd_add(DoubleDouble(2.0 * cosine_sum.hi, 2.0 * cosine_sum.lo), correction_minus_level).hi
    if abs(value) < _LOWEST_ABS_VALUE_WITH_FLOAT64_COSINES:
        cosine_sum = _sum_of_cosines(t, theta, n_terms, has_double_double_cosines=True)
        value = dd_add(DoubleDouble(2.0 * cosine_sum.hi, 2.0 * cosine_sum.lo), correction_minus_level).hi
    return value


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _sum_of_cosines(
    t: DoubleDouble, theta: DoubleDouble, n_terms: int, has_double_double_cosines: bool
) -> DoubleDouble:
    """Return the sum over ``n`` from 1 to `n_terms` of ``cos(theta - t*ln(n))/sqrt(n)``.

    With `has_double_double_cosines`, each term is computed as a double-double; without it, each term is a float64. The
    angles and the sum are double-doubles in both cases.
    """
    total = DoubleDouble(0.0, 0.0)
    for n in range(n_terms, 0, -1):
        angle = dd_sub(theta, dd_mul(t, dd_log_of_integer(n)))
        if has_double_double_cosines:
            cosine = dd_sin_pi(dd_add_float(dd_div(angle, DD_PI), 0.5))
            total = dd_add(total, dd_div(cosine, dd_sqrt(DoubleDouble(float(n), 0.0))))
        else:
            total = dd_add_float(total, cosine_and_sine_of_double_double(angle)[0] / math.sqrt(float(n)))
    return total


@numba.njit
def _correction(a: DoubleDouble, n_terms: int, theta_remainder: float) -> float:
    """Return the correction of the Riemann-Siegel formula, for ``a = sqrt(t/(2*pi))`` with integer part `n_terms`."""
    p = 1.0 - 2.0 * ((a.hi - n_terms) + a.lo)
    total = complex(0.0, 0.0)
    reciprocal_power_of_a = 1.0
    for k in range(len(RIEMANN_SIEGEL_COEFFICIENTS)):
        if _UPPER_BOUNDS_OF_C[k] * reciprocal_power_of_a < _TOLERANCE:
            break
        # --- C_k(p), by Horner's rule in p^2 ----
        coefficients = RIEMANN_SIEGEL_COEFFICIENTS[k]
        c_k = complex(0.0, 0.0)
        for i in range(len(coefficients) - 1, -1, -1):
            c_k = c_k * (p * p) + coefficients[i]
        if k % 2 == 1:
            c_k *= p
        total += c_k * reciprocal_power_of_a
        reciprocal_power_of_a /= a.hi
    correction = (
        2.0 / math.sqrt(a.hi) * (total.real * math.cos(theta_remainder) - total.imag * math.sin(theta_remainder))
    )
    if n_terms % 2 == 0:
        return -correction
    else:
        return correction
