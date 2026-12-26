"""This module holds the Airy functions ``Ai`` and ``Bi``, their values at ``r + offset``, and differences of 2 values.

``Ai`` and ``Bi`` are the 2 standard solutions of ``y'' = x*y`` (DLMF 9.2.1). For ``x < 0`` both oscillate, with
zeros that get closer together further left. For ``x > 0``, ``Ai`` decays and ``Bi`` grows, both faster than an
exponential: with ``zeta = 2/3*x^(3/2)``, they are about ``exp(-zeta)/(2*sqrt(pi)*x^(1/4))`` and
``exp(zeta)/(sqrt(pi)*x^(1/4))``.

**The functions are computed only from -11.5 up,** and return NaN further left. That range holds the first 8 zeros of
``Ai`` and the first 9 of ``Bi``. Further left, the zeros look more and more like those of a sine, and
computing the functions there would need another method.

`airy_ai` and `airy_bi` are within 9 ulps, also next to their zeros. They compute their value in 1 of these ways:

- **up to 8 for ``Ai`` and up to 10.5 for ``Bi``:** the Maclaurin series (DLMF 9.4.1 and 9.4.3) in double-double
  arithmetic. The terms cancel for ``x < 0``, and for ``Ai`` also for ``x > 0``, by up to 13 digits, which leaves
  enough of the 32 digits of a double-double;
- **above 8, ``Ai``:** ``Ai(x) = sqrt(x/3)/pi*K_(1/3)(zeta)`` (DLMF 9.6.2), with the modified Bessel function
  ``K_(1/3)`` from Steed's continued fraction;
- **above 10.5, ``Bi``:** the asymptotic series (DLMF 9.7.7), whose smallest term there is below 1e-19.

`airy_ai_difference` and `airy_bi_difference` compute ``F(r + offset) - F(r)``, where ``F`` is ``Ai`` or ``Bi``, without
cancellation next to ``offset = 0``. `airy_ai_of_sum` and `airy_bi_of_sum` compute ``F(r + offset)`` without rounding
``r + offset`` to a float64, which keeps the result accurate next to a zero of ``F``.

For ``r`` from -11.5 to 8, these 4 functions compute their value in 1 of 2 ways:

- where ``|offset|`` is at most ``1/sqrt(1 + |r|)``, they sum the Taylor series of ``F`` about ``r``, whose
  terms follow from ``F(r)``, ``F'(r)`` and the differential equation;
- elsewhere, they compute ``F(r + offset)`` with `airy_ai` or `airy_bi`.

Sources: the function ``CF2_ik`` of Boost.Math's ``bessel_ik.hpp``, for Steed's continued fraction; the formulas of the
NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/9).
"""

# The function `_steed_continued_fraction_minus_1` is ported from C++ code under the Boost Software License 1.0,
# Copyright (c) 2006 Xiaogang Zhang and Copyright (c) 2024 Matt Borland; THIRD_PARTY_NOTICES.md holds that code's
# copyright and license notice.

import math

import numba

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_div_float,
    dd_mul,
    dd_mul_float,
    dd_sqrt,
    dd_sub,
    two_product,
)

# Every public function of this module returns NaN where it would evaluate an Airy function left of `LOWEST_AIRY_X`.
LOWEST_AIRY_X = -11.5
# The largest ``r`` of `airy_ai_difference` and `airy_bi_difference` is the largest x at which the Maclaurin series
# gives the derivatives of both functions to float64 accuracy.
HIGHEST_R_OF_AIRY_DIFFERENCE = 8.0
_MACLAURIN_MAX_X_OF_AI = 8.0
_MACLAURIN_MAX_X_OF_BI = 10.5
# Above these x, Ai is 0, because it is smaller than the smallest subnormal float64, and Bi overflows.
_AI_MAX_EVALUATED_X = 110.0
_BI_MAX_EVALUATED_X = 105.0

# These are Ai(0), -Ai'(0) and sqrt(3) as double-doubles, computed with mpmath.
_AI_AT_0 = DoubleDouble(0.3550280538878172, 2.05233632436212e-17)
_MINUS_AI_DERIVATIVE_AT_0 = DoubleDouble(0.2588194037928068, -2.522243111610832e-17)
_SQRT_3 = DoubleDouble(1.7320508075688772, 1.0035084221806903e-16)
_INVERSE_SQRT_PI = 0.5641895835477563
# The Maclaurin series stops once its terms are below this fraction of the largest term, the accuracy of a
# double-double.
_MACLAURIN_TOLERANCE = 1e-34

# The Taylor series stops once its last `_SERIES_N_SMALL_TERMS` terms are each below `_SERIES_TOLERANCE` times the sum:
# each term depends on the 3 before it, so fewer small terms do not show that the sum has converged. The asymptotic
# series of Bi and Steed's continued fraction use `_SERIES_TOLERANCE` in their stopping tests too.
_SERIES_N_SMALL_TERMS = 3
_SERIES_TOLERANCE = 2.0**-60


@numba.njit
def airy_ai(x: float) -> float:
    """Return the Airy function ``Ai(x)``, within 9 ulps; the value is NaN below -11.5 and for NaN, and 0 above 110."""
    if not x >= LOWEST_AIRY_X:
        return math.nan
    elif x <= _MACLAURIN_MAX_X_OF_AI:
        return _airy_functions_and_derivatives_by_maclaurin_series(x)[0]
    elif x <= _AI_MAX_EVALUATED_X:
        zeta = _exponent_zeta(x)
        denominator = math.sqrt(math.sqrt(x)) * (1.0 + _steed_continued_fraction_minus_1(1.0 / 3.0, zeta.hi))
        # exp(-zeta) is applied as 2 factors, so that only the last product can be subnormal; 1 - zeta.lo corrects for
        # the low part of zeta
        exp_of_minus_half_zeta = math.exp(-0.5 * zeta.hi)
        return 0.5 * _INVERSE_SQRT_PI / denominator * exp_of_minus_half_zeta * (1.0 - zeta.lo) * exp_of_minus_half_zeta
    else:
        return 0.0


@numba.njit
def airy_bi(x: float) -> float:
    """Return the Airy function ``Bi(x)``, within 9 ulps; the value is NaN below -11.5 and for NaN.

    The result is infinite above about 104.4, where ``Bi`` overflows float64.
    """
    if not x >= LOWEST_AIRY_X:
        return math.nan
    elif x <= _MACLAURIN_MAX_X_OF_BI:
        return _airy_functions_and_derivatives_by_maclaurin_series(x)[1]
    elif x <= _BI_MAX_EVALUATED_X:
        zeta = _exponent_zeta(x)
        factor = _INVERSE_SQRT_PI / math.sqrt(math.sqrt(x)) * _asymptotic_series_of_bi(zeta.hi)
        # exp(zeta) is applied as 2 factors, because it overflows before Bi does; 1 + zeta.lo corrects for the low part
        # of zeta
        exp_of_half_zeta = math.exp(0.5 * zeta.hi)
        return factor * exp_of_half_zeta * (1.0 + zeta.lo) * exp_of_half_zeta
    else:
        return math.inf


@numba.njit
def airy_ai_difference(offset: float, r: float) -> float:
    """Return ``Ai(r + offset) - Ai(r)`` for ``r`` from -11.5 to 8, without cancellation next to ``offset = 0``.

    The result is NaN for another ``r``, for ``r + offset`` below -11.5, and where ``offset`` or ``r`` is NaN.
    """
    if not (LOWEST_AIRY_X <= r <= HIGHEST_R_OF_AIRY_DIFFERENCE and r + offset >= LOWEST_AIRY_X):
        return math.nan
    else:
        ai, _, ai_derivative, _ = _airy_functions_and_derivatives_by_maclaurin_series(r)
        if _is_within_taylor_series_range(offset, r):
            return _difference_by_taylor_series(offset, r, ai, ai_derivative)
        else:
            return airy_ai(r + offset) - ai


@numba.njit
def airy_bi_difference(offset: float, r: float) -> float:
    """Return ``Bi(r + offset) - Bi(r)`` for ``r`` from -11.5 to 8, without cancellation next to ``offset = 0``.

    The result is NaN for another ``r``, for ``r + offset`` below -11.5, and where ``offset`` or ``r`` is NaN.
    """
    if not (LOWEST_AIRY_X <= r <= HIGHEST_R_OF_AIRY_DIFFERENCE and r + offset >= LOWEST_AIRY_X):
        return math.nan
    else:
        _, bi, _, bi_derivative = _airy_functions_and_derivatives_by_maclaurin_series(r)
        if _is_within_taylor_series_range(offset, r):
            return _difference_by_taylor_series(offset, r, bi, bi_derivative)
        else:
            return airy_bi(r + offset) - bi


@numba.njit
def airy_ai_of_sum(offset: float, r: float) -> float:
    """Return ``Ai(r + offset)`` for ``r`` from -11.5 to 8, without rounding ``r + offset`` to a float64 next to ``r``.

    With ``r`` the float64 nearest to a zero of ``Ai``, the result keeps its relative accuracy also where ``r + offset``
    lies closer to the zero than the spacing of the floats there.

    For ``r`` below -11.5 or above 8, ``r + offset`` is rounded. The result is NaN
    where ``r + offset`` is below -11.5, and where ``offset`` or ``r`` is NaN.
    """
    if r + offset < LOWEST_AIRY_X:
        return math.nan
    elif LOWEST_AIRY_X <= r <= HIGHEST_R_OF_AIRY_DIFFERENCE and _is_within_taylor_series_range(offset, r):
        ai, _, ai_derivative, _ = _airy_functions_and_derivatives_by_maclaurin_series(r)
        return ai + _difference_by_taylor_series(offset, r, ai, ai_derivative)
    else:
        return airy_ai(r + offset)


@numba.njit
def airy_bi_of_sum(offset: float, r: float) -> float:
    """Return ``Bi(r + offset)`` for ``r`` from -11.5 to 8, without rounding ``r + offset`` to a float64 next to ``r``.

    With ``r`` the float64 nearest to a zero of ``Bi``, the result keeps its relative accuracy also where ``r + offset``
    lies closer to the zero than the spacing of the floats there.

    For ``r`` below -11.5 or above 8, ``r + offset`` is rounded. The result is NaN
    where ``r + offset`` is below -11.5, and where ``offset`` or ``r`` is NaN.
    """
    if r + offset < LOWEST_AIRY_X:
        return math.nan
    elif LOWEST_AIRY_X <= r <= HIGHEST_R_OF_AIRY_DIFFERENCE and _is_within_taylor_series_range(offset, r):
        _, bi, _, bi_derivative = _airy_functions_and_derivatives_by_maclaurin_series(r)
        return bi + _difference_by_taylor_series(offset, r, bi, bi_derivative)
    else:
        return airy_bi(r + offset)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _airy_functions_and_derivatives_by_maclaurin_series(x: float) -> tuple[float, float, float, float]:
    """Return ``Ai(x)``, ``Bi(x)``, ``Ai'(x)`` and ``Bi'(x)`` from the Maclaurin series, in double-double arithmetic.

    With the 2 series ``f = 1 + x^3/(2*3) + x^6/(2*3*5*6) + ...`` and ``g = x + x^4/(3*4) + x^7/(3*4*6*7) + ...``,
    ``Ai = Ai(0)*f + Ai'(0)*g`` and ``Bi = sqrt(3)*(Ai(0)*f - Ai'(0)*g)`` (DLMF 9.4.1 and 9.4.3).
    """
    x_squared = two_product(x, x)
    x_cubed = dd_mul_float(x_squared, x)
    # g is summed as g/x, because the term of g' with x^k is the term of g/x with x^k, times k + 1
    f_term, g_term_over_x = DoubleDouble(1.0, 0.0), DoubleDouble(1.0, 0.0)
    f, g_over_x = f_term, g_term_over_x
    f_derivative, g_derivative = DoubleDouble(0.0, 0.0), g_term_over_x
    largest_term_size = 1.0
    term_size = 1.0
    k = 0
    while term_size > _MACLAURIN_TOLERANCE * largest_term_size:
        k += 3
        f_derivative = dd_add(f_derivative, dd_div_float(dd_mul(f_term, x_squared), k - 1.0))
        f_term = dd_div_float(dd_mul(f_term, x_cubed), (k - 1.0) * k)
        g_term_over_x = dd_div_float(dd_mul(g_term_over_x, x_cubed), k * (k + 1.0))
        f = dd_add(f, f_term)
        g_over_x = dd_add(g_over_x, g_term_over_x)
        g_derivative = dd_add(g_derivative, dd_mul_float(g_term_over_x, k + 1.0))
        # the factor k makes the stopping test cover the terms of the derivatives, which are larger
        term_size = k * (abs(f_term.hi) + abs(g_term_over_x.hi))
        largest_term_size = max(largest_term_size, term_size)
    # --- from f and g to Ai and Bi --------------
    p, q = dd_mul(_AI_AT_0, f), dd_mul(_MINUS_AI_DERIVATIVE_AT_0, dd_mul_float(g_over_x, x))
    p_derivative, q_derivative = dd_mul(_AI_AT_0, f_derivative), dd_mul(_MINUS_AI_DERIVATIVE_AT_0, g_derivative)
    return (
        dd_sub(p, q).hi,
        dd_mul(_SQRT_3, dd_add(p, q)).hi,
        dd_sub(p_derivative, q_derivative).hi,
        dd_mul(_SQRT_3, dd_add(p_derivative, q_derivative)).hi,
    )


@numba.njit
def _exponent_zeta(x: float) -> DoubleDouble:
    """Return ``zeta = 2/3*x^(3/2)`` as a double-double, because rounding a large ``zeta`` would shift ``exp(zeta)``."""
    return dd_div_float(dd_mul_float(dd_sqrt(DoubleDouble(x, 0.0)), 2.0 * x), 3.0)


@numba.njit
def _asymptotic_series_of_bi(zeta: float) -> float:
    """Return the series of DLMF 9.7.7, the sum of ``u_k/zeta^k`` over ``k >= 0``, up to its smallest term.

    The coefficients are ``u_0 = 1`` and ``u_k = (6*k - 5)*(6*k - 1)/(72*k)*u_(k-1)`` (DLMF 9.7.2).
    """
    term = 1.0
    total = 1.0
    ratio = 0.0
    k = 0
    while term > _SERIES_TOLERANCE * total and ratio < 1.0:
        k += 1
        ratio = (6.0 * k - 5.0) * (6.0 * k - 1.0) / (72.0 * k * zeta)
        term *= ratio
        total += term
    return total


@numba.njit
def _steed_continued_fraction_minus_1(nu: float, z: float) -> float:
    """Return ``S - 1`` for ``z > 2``, with ``S`` such that ``K_nu(z) = sqrt(pi/(2*z))*exp(-z)/S``.

    ``K_nu`` is the modified Bessel function of the 2nd kind. The function ports ``S`` of Boost.Math's ``CF2_ik`` in
    ``bessel_ik.hpp``, which sums Steed's continued fraction (I. J. Thompson and A. R. Barnett, Journal of Computational
    Physics 64 (1986) 490-509).

    The function sums ``S - 1``, because adding each term to 1 would round the sum at every step.
    """
    a = nu * nu - 0.25
    b = 2.0 * (z + 1.0)
    d = 1.0 / b
    delta = d
    previous, current = 0.0, 1.0
    c = -a
    q_sum = -a
    total = q_sum * delta
    k = 1
    while abs(q_sum * delta) > _SERIES_TOLERANCE:
        k += 1
        a -= 2.0 * (k - 1)
        b += 2.0
        d = 1.0 / (b + a * d)
        delta *= b * d - 1.0
        previous, current = current, (previous - (b - 2.0) * current) / a
        c *= -a / k
        q_sum += c * current
        total += q_sum * delta
    return total


# ==================================================================================================
#  Helpers: the Taylor series
# ==================================================================================================
@numba.njit
def _is_within_taylor_series_range(offset: float, r: float) -> bool:
    """Return whether `_difference_by_taylor_series` applies; False where ``r`` or ``offset`` is NaN.

    The exponent or phase of the Airy functions is about ``2/3*|x|^(3/2)``. The condition ``offset^2*(1 + |r|) <= 1``
    keeps the change of that exponent or phase from ``r`` to ``r + offset`` below about 1. That keeps the terms of the
    series small, so that summing them loses little accuracy.
    """
    return offset * offset * (1.0 + abs(r)) <= 1.0


@numba.njit
def _difference_by_taylor_series(offset: float, r: float, y_at_r: float, derivative_at_r: float) -> float:
    """Return ``y(r + offset) - y(r)`` for a solution ``y`` of ``y'' = x*y``, by its Taylor series about ``r``.

    The terms ``a_k`` of the series at ``offset`` start
    with ``a_0 = y(r)`` and ``a_1 = y'(r)*offset``. The differential equation then gives the recurrence
    ``a_(k+2) = (r*offset^2*a_k + offset^3*a_(k-1))/((k + 1)*(k + 2))``, with ``a_(-1) = 0``.

    The loop does not end for NaN, so the caller rules NaN out first.
    """
    r_times_offset_squared = r * offset * offset
    offset_cubed = offset * offset * offset
    a_minus_1, a_0, a_1 = 0.0, y_at_r, derivative_at_r * offset
    total = a_1
    n_small_terms = 0
    k = 1
    while n_small_terms < _SERIES_N_SMALL_TERMS:
        k += 1
        # compute a_k from a_(k-2) and a_(k-3)
        a_2 = (r_times_offset_squared * a_0 + offset_cubed * a_minus_1) / ((k - 1) * k)
        a_minus_1, a_0, a_1 = a_0, a_1, a_2
        total += a_2
        if abs(a_2) <= _SERIES_TOLERANCE * abs(total):
            n_small_terms += 1
        else:
            n_small_terms = 0
    return total
