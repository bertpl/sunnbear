"""This module holds Tricomi's function ``U(a, b, x)`` for a small ``x``, as a combination of 2 power series.

- For a ``b`` that is no integer, ``U`` is a sum of 2 values of Kummer's function ``M`` (DLMF 13.2.42).
- For an integer ``b``, the 2 terms of that formula are infinite, and ``U`` is the limit of their sum, which contains
  ``ln(x)`` and the digamma function ``psi`` (DLMF 13.2.9).

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/13).
"""

import math

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_div_float,
    dd_log,
    dd_mul,
    dd_mul_float,
    dd_power,
    dd_sub,
)
from sunnbear._core.utils.math_functions.special_functions.gamma import dd_digamma, dd_reciprocal_gamma

from .series import POWER_SERIES_TOLERANCE, kummer_m_power_series

_ONE = DoubleDouble(1.0, 0.0)
# `_EULER_MASCHERONI` holds Euler's constant, which is -psi(1), to a relative error of about 2^-106; mpmath computed it
# at 50 digits.
_EULER_MASCHERONI = DoubleDouble(0.5772156649015329, -4.942915152430645e-18)


@numba.njit
def tricomi_u_by_connection_formula(a: DoubleDouble, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``U(a, b, x)`` for ``b >= 1`` and a small ``x > 0``.

    Neither `a` nor ``a - b + 1`` may be 0, -1, -2, ...
    """
    if b.lo == 0.0 and b.hi == math.floor(b.hi):
        # U(a, n + 1, x) is the sum of 2 parts, of which the 2nd is 0 for n = 0 (DLMF 13.2.9)
        n = int(b.hi) - 1
        logarithmic_part = _logarithmic_part_of_tricomi_u(a, n, x)
        if n == 0:
            return logarithmic_part
        else:
            return dd_add(logarithmic_part, _inverse_power_part_of_tricomi_u(a, n, x))
    else:
        return _tricomi_u_for_noninteger_b(a, b, x)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _tricomi_u_for_noninteger_b(a: DoubleDouble, b: DoubleDouble, x: DoubleDouble) -> DoubleDouble:
    """Return ``U(a, b, x)`` for a `b` that is no integer, from 2 values of Kummer's function ``M`` (DLMF 13.2.42).

    The result is ``Gamma(1 - b)/Gamma(a - b + 1)*M(a, b, x)`` plus
    ``Gamma(b - 1)/Gamma(a)*x^(1 - b)*M(a - b + 1, 2 - b, x)``.

    Next to an integer `b`, the 2 terms are large and cancel, so the relative error of the result grows in proportion
    to 1 over the distance of `b` from that integer.
    """
    one_minus_b = dd_sub(_ONE, b)
    a_minus_b_plus_1 = dd_add(a, one_minus_b)
    regular_part = dd_mul(
        dd_div(dd_reciprocal_gamma(a_minus_b_plus_1), dd_reciprocal_gamma(one_minus_b)),
        kummer_m_power_series(a, b, x),
    )
    singular_part_without_power = dd_mul(
        dd_div(dd_reciprocal_gamma(a), dd_reciprocal_gamma(dd_add_float(b, -1.0))),
        kummer_m_power_series(a_minus_b_plus_1, dd_add_float(one_minus_b, 1.0), x),
    )
    return dd_add(regular_part, dd_mul(singular_part_without_power, dd_power(x, one_minus_b)))


@numba.njit
def _logarithmic_part_of_tricomi_u(a: DoubleDouble, n: int, x: DoubleDouble) -> DoubleDouble:
    """Return the part of ``U(a, n + 1, x)`` that contains ``ln(x)``.

    It is ``(-1)^(n+1)/(n!*Gamma(a - n))`` times the sum over ``k >= 0`` of ``(a)_k*x^k/((n + 1)_k*k!)*B_k``, with
    ``B_k = ln(x) + psi(a + k) - psi(1 + k) - psi(n + k + 1)``. As ``psi(y + 1) = psi(y) + 1/y`` (DLMF 5.5.2), each
    ``B_k`` follows from the one before it.
    """
    # --- B_0 ------------------------------------
    # psi(1 + n) = -gamma + 1 + 1/2 + ... + 1/n
    log_and_digamma_sum = dd_add(dd_add(dd_log(x), dd_digamma(a)), dd_mul_float(_EULER_MASCHERONI, 2.0))
    for j in range(1, n + 1):
        log_and_digamma_sum = dd_sub(log_and_digamma_sum, dd_div_float(_ONE, float(j)))
    # --- the series -----------------------------
    coefficient = _ONE
    total = log_and_digamma_sum
    k = 0
    is_converged = False
    while not is_converged:
        a_plus_k = dd_add_float(a, float(k))
        coefficient = dd_mul(coefficient, dd_div_float(dd_mul(a_plus_k, x), (n + 1.0 + k) * (k + 1.0)))
        log_and_digamma_sum = dd_add(log_and_digamma_sum, dd_div(_ONE, a_plus_k))
        log_and_digamma_sum = dd_sub(log_and_digamma_sum, dd_div_float(_ONE, k + 1.0))
        log_and_digamma_sum = dd_sub(log_and_digamma_sum, dd_div_float(_ONE, n + k + 1.0))
        k += 1
        term = dd_mul(coefficient, log_and_digamma_sum)
        total = dd_add(total, term)
        # the terms stay small only once a + k no longer changes sign and x^k/k! no longer grows
        is_past_growth = a.hi + k > 0.0 and n + k > x.hi
        # the negated comparison also ends the loop at NaN
        is_converged = is_past_growth and not abs(term.hi) > POWER_SERIES_TOLERANCE * abs(total.hi)
    # --- the factor before the sum --------------
    factor = dd_reciprocal_gamma(dd_add_float(a, -float(n)))
    for j in range(2, n + 1):
        factor = dd_div_float(factor, float(j))
    if n % 2 == 0:
        factor = DoubleDouble(-factor.hi, -factor.lo)
    return dd_mul(factor, total)


@numba.njit
def _inverse_power_part_of_tricomi_u(a: DoubleDouble, n: int, x: DoubleDouble) -> DoubleDouble:
    """Return the part of ``U(a, n + 1, x)`` that is a polynomial in ``1/x``, for ``n >= 1``.

    It is ``1/Gamma(a)`` times the sum over ``k`` from 1 to ``n`` of ``c_k*x^(-k)``, with
    ``c_k = (k - 1)!*(1 - a + k)_(n - k)/(n - k)!``. Horner's rule evaluates it from ``k = n`` down.
    """
    coefficient = _ONE
    for j in range(2, n):
        coefficient = dd_mul_float(coefficient, float(j))
    total = dd_div(coefficient, x)
    for k in range(n, 1, -1):
        # c_(k-1) = c_k*(k - a)/((k - 1)*(n - k + 1))
        k_minus_a = dd_sub(DoubleDouble(float(k), 0.0), a)
        coefficient = dd_div_float(dd_mul(coefficient, k_minus_a), (k - 1.0) * (n - k + 1.0))
        total = dd_div(dd_add(total, coefficient), x)
    return dd_mul(total, dd_reciprocal_gamma(a))
