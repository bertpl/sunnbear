"""This module holds the modified Bessel function of the 2nd kind of real order, ``K_nu(x)``.

``K_nu(x)`` decreases for ``x > 0``: next to its pole at ``x = 0`` it is about ``Gamma(nu)/2*(2/x)^nu``, or ``-ln(x)``
for ``nu = 0``, and for a large ``x`` it goes to 0 as ``sqrt(pi/(2*x))*exp(-x)``.

`bessel_kv` computes ``K_nu(x)`` in 1 of 2 regimes, depending on ``x``. Each regime gives ``K`` at the orders ``v`` and
``v + 1``, where ``v`` is ``nu`` minus its nearest integer, and the forward recurrence of DLMF 10.29.1, whose terms are
all positive, computes ``K_nu`` from these 2 values:

- **Temme's series,** for ``x <= 4``;
- **Steed's method,** above 4: a continued fraction gives ``exp(x)*K``.

`bessel_kv_difference` computes ``K_nu(y) - K_nu(r)`` without cancellation next to ``y = r``.

`bessel_kv` takes 3 to 13 microseconds per value. It takes longest just above ``x = 4``, where the continued fraction
needs the most steps.

Sources:

- Boost.Math's ``bessel_ik.hpp``, for Temme's series and the continued fraction;
- the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/10).

References:
    - Temme, N. M. (1975). On the Numerical Evaluation of the Modified Bessel Function of the Third Kind. Journal of
      Computational Physics, 19(3), 324-337. https://doi.org/10.1016/0021-9991(75)90082-0
    - Thompson, I. J., and Barnett, A. R. (1986). Coulomb and Bessel Functions of Complex Arguments and Order. Journal
      of Computational Physics, 64(2), 490-509. https://doi.org/10.1016/0021-9991(86)90046-X
"""
# Temme's series in `_bessel_kv_and_kv_of_next_order_by_temme_series` and the continued fraction in
# `_bessel_kv_scaled_and_kv_scaled_of_next_order_by_steed_method` are ported from C++ code under the Boost Software
# License 1.0, Copyright (c) 2006 Xiaogang Zhang and Copyright (c) 2024 Matt Borland; THIRD_PARTY_NOTICES.md holds that
# code's copyright and license notice.

import math

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_div_float,
    dd_exp,
    dd_log,
    dd_mul,
    dd_mul_float,
    dd_sqrt,
    dd_sub,
    two_product,
    two_sum,
)

from .exponential_factor import times_exponential
from .limits_and_tolerance import LARGEST_EVALUATED_X, LARGEST_ORDER, RELATIVE_TOLERANCE
from .taylor_series import difference_by_taylor_series, is_within_taylor_series_range
from .temme_g1_and_g2 import temme_g1_and_g2

# Below `_TEMME_MAX_X`, Temme's series needs fewer steps than the continued fraction, which does not converge at 0.
_TEMME_MAX_X = 4.0
# Below `_SINHC_SERIES_MAX_ABS_SIGMA`, the first 3 terms of the Taylor series give sinh(sigma)/sigma to 1e-27.
_SINHC_SERIES_MAX_ABS_SIGMA = 1e-4


@numba.njit
def bessel_kv(nu: float, x: float) -> float:
    """Return ``K_nu(x)`` for a real order ``nu`` from 0 to 100 and ``x >= 0``.

    The result is within 2 ulps of the exact value where that value is above about 1e-290. It is infinite at ``x = 0``
    and where ``K_nu(x)`` overflows, and 0 where it underflows. It is NaN for a negative ``x``, for an order outside
    ``[0, 100]``, where the accuracy is not verified, and for NaN.

    An ``x`` equal to the smallest float above 0 counts as 0, because the function computes with ``x/2``, which then
    rounds to 0.
    """
    if not (0.0 <= nu <= LARGEST_ORDER and x >= 0.0):
        return math.nan
    elif 0.5 * x == 0.0:
        return math.inf
    else:
        return _bessel_kv_and_kv_of_next_order(nu, x)[0]


@numba.njit
def bessel_kv_difference(nu: float, y: float, offset: float, r: float) -> float:
    """Return ``K_nu(y) - K_nu(r)`` for ``y >= 0`` and ``r > 0``, with full precision next to ``y = r``.

    `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``. Next to ``y = r``, the
    function sums the Taylor series of ``K_nu`` about ``r``, without its constant term; elsewhere, it subtracts the 2
    values of ``K_nu``.

    The subtraction loses precision, up to about 2 digits, only for an order close to 0 where ``y`` and ``r`` are both
    far below 1, because ``K_nu`` then changes as slowly as ``-ln(x)``, so the 2 values partly cancel.

    The result is NaN where `bessel_kv` is NaN at ``y`` or ``r``, where `bessel_kv` overflows at both, and where ``r``
    is 0.
    """
    if not (0.0 <= nu <= LARGEST_ORDER and r > 0.0):
        return math.nan
    elif is_within_taylor_series_range(nu, offset, r):
        value_at_r, value_of_next_order_at_r = _bessel_kv_and_kv_of_next_order(nu, r)
        derivative_at_r = nu / r * value_at_r - value_of_next_order_at_r  # DLMF 10.29.2
        return difference_by_taylor_series(nu, offset, r, value_at_r, derivative_at_r)
    else:
        return bessel_kv(nu, y) - bessel_kv(nu, r)


@numba.njit
def bessel_kv_scaled_and_kv_scaled_of_next_order(nu: float, x: float) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``exp(x)*K_nu(x)`` and ``exp(x)*K_(nu+1)(x)``, for ``x > _TEMME_MAX_X`` and an order from 0 to 101."""
    n = math.floor(nu + 0.5)
    v = nu - n
    scaled_k, scaled_k_next = _bessel_kv_scaled_and_kv_scaled_of_next_order_by_steed_method(v, x)
    return _forward_recurrence_of_bessel_kv(v, x, n, scaled_k, scaled_k_next)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _bessel_kv_and_kv_of_next_order(nu: float, x: float) -> tuple[float, float]:
    """Return ``K_nu(x)`` and ``K_(nu+1)(x)`` for ``x > 0`` and an order from 0 to 100."""
    if x <= _TEMME_MAX_X:
        n = math.floor(nu + 0.5)
        v = nu - n
        bessel_k, bessel_k_next = _bessel_kv_and_kv_of_next_order_by_temme_series(v, x)
        bessel_k, bessel_k_next = _forward_recurrence_of_bessel_kv(v, x, n, bessel_k, bessel_k_next)
        # where K overflows, the `hi` part of its double-double is infinite or NaN, and the result is infinite
        value = bessel_k.hi if math.isfinite(bessel_k.hi) else math.inf
        value_of_next_order = bessel_k_next.hi if math.isfinite(bessel_k_next.hi) else math.inf
        return value, value_of_next_order
    elif x <= LARGEST_EVALUATED_X:
        scaled_k, scaled_k_next = bessel_kv_scaled_and_kv_scaled_of_next_order(nu, x)
        return times_exponential(scaled_k, -x), times_exponential(scaled_k_next, -x)
    else:
        return 0.0, 0.0


@numba.njit
def _forward_recurrence_of_bessel_kv(
    v: float, x: float, n_steps: int, bessel_k: DoubleDouble, bessel_k_next: DoubleDouble
) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``K_(v+n)(x)`` and ``K_(v+n+1)(x)`` for ``n = n_steps``.

    The function starts from ``bessel_k = K_v(x)`` and ``bessel_k_next = K_(v+1)(x)``.

    The recurrence ``K_(v+j+1) = 2*(v + j)/x*K_(v+j) + K_(v+j-1)`` (DLMF 10.29.1) also holds for ``exp(x)*K``.
    """
    two_over_x = dd_div_float(DoubleDouble(2.0, 0.0), x)
    for j in range(1, n_steps + 1):
        coefficient = dd_mul(two_sum(v, float(j)), two_over_x)
        bessel_k, bessel_k_next = bessel_k_next, dd_add(dd_mul(coefficient, bessel_k_next), bessel_k)
    return bessel_k, bessel_k_next


# ==================================================================================================
#  Helpers: Temme's series
# ==================================================================================================
@numba.njit
def _bessel_kv_and_kv_of_next_order_by_temme_series(v: float, x: float) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``K_v(x)`` and ``K_(v+1)(x)`` for ``|v| <= 1/2`` and ``0 < x <= _TEMME_MAX_X``, by Temme's series.

    The function ports Boost.Math's function ``temme_ik`` of ``bessel_ik.hpp``, and keeps its variable names, which are
    those of Temme's article.

    The results are ``K_v = sum over k >= 0 of c_k*f_k`` and ``K_(v+1) = (2/x)*sum over k >= 0 of c_k*h_k``, with
    ``c_k = (x^2/4)^k/k!``. The loop computes ``f_k``, ``p_k`` and ``q_k`` from their values at ``k - 1``, and
    ``h_k = p_k - k*f_k``.
    """
    # --- the terms with the gamma function ------
    g1, g2 = temme_g1_and_g2(v)
    v_g1 = dd_mul_float(g1, v)
    reciprocal_gamma_of_1_plus_v = dd_sub(g2, v_g1)
    reciprocal_gamma_of_1_minus_v = dd_add(g2, v_g1)
    # --- the first terms of the 2 sums ----------
    a = dd_log(DoubleDouble(0.5 * x, 0.0))
    sigma = dd_mul_float(a, -v)
    b = dd_exp(DoubleDouble(-sigma.hi, -sigma.lo))
    inverse_b = dd_exp(sigma)
    cosh_sigma = dd_mul_float(dd_add(inverse_b, b), 0.5)
    if abs(sigma.hi) < _SINHC_SERIES_MAX_ABS_SIGMA:
        sigma_squared = dd_mul(sigma, sigma)
        d = dd_add_float(dd_add_float(dd_div_float(sigma_squared, 6.0), sigma_squared.hi**2 / 120.0), 1.0)
    else:
        d = dd_div(dd_mul_float(dd_sub(inverse_b, b), 0.5), sigma)
    p = dd_div(dd_mul_float(inverse_b, 0.5), reciprocal_gamma_of_1_plus_v)
    q = dd_div(dd_mul_float(b, 0.5), reciprocal_gamma_of_1_minus_v)
    f = dd_div(
        dd_sub(dd_mul(cosh_sigma, g1), dd_mul(dd_mul(d, a), g2)),
        dd_mul(reciprocal_gamma_of_1_plus_v, reciprocal_gamma_of_1_minus_v),
    )
    # --- the 2 sums -----------------------------
    quarter_x_squared = two_product(0.5 * x, 0.5 * x)
    factor = DoubleDouble(1.0, 0.0)
    total, total_of_next_order = f, p
    k = 1.0
    is_converged = False
    while not is_converged:
        k_minus_v, k_plus_v = two_sum(k, -v), two_sum(k, v)
        f = dd_div(dd_add(dd_add(dd_mul_float(f, k), p), q), dd_mul(k_minus_v, k_plus_v))
        p = dd_div(p, k_minus_v)
        q = dd_div(q, k_plus_v)
        h = dd_sub(p, dd_mul_float(f, k))
        factor = dd_div_float(dd_mul(factor, quarter_x_squared), k)
        term, term_of_next_order = dd_mul(factor, f), dd_mul(factor, h)
        total, total_of_next_order = dd_add(total, term), dd_add(total_of_next_order, term_of_next_order)
        is_total_converged = abs(term.hi) <= RELATIVE_TOLERANCE * abs(total.hi)
        is_total_of_next_order_converged = abs(term_of_next_order.hi) <= RELATIVE_TOLERANCE * total_of_next_order.hi
        is_converged = is_total_converged and is_total_of_next_order_converged
        k += 1.0
    return total, dd_div_float(dd_mul_float(total_of_next_order, 2.0), x)


# ==================================================================================================
#  Helpers: Steed's method
# ==================================================================================================
@numba.njit
def _bessel_kv_scaled_and_kv_scaled_of_next_order_by_steed_method(
    v: float, x: float
) -> tuple[DoubleDouble, DoubleDouble]:
    """Return ``exp(x)*K_v(x)`` and ``exp(x)*K_(v+1)(x)`` for ``|v| <= 1/2`` and ``x > _TEMME_MAX_X``.

    Steed's method evaluates a continued fraction ``fraction`` together with a sum ``S``, and

        exp(x)*K_v(x) = sqrt(pi/(2*x))/S
        K_(v+1)(x) = K_v(x)*(v + 1/2 + x + (v^2 - 1/4)*fraction)/x

    The function ports Boost.Math's function ``CF2_ik`` of ``bessel_ik.hpp``, and leaves out its rescaling of ``c`` and
    ``current``, which stay within float64's range for these ``x``. The number of steps grows as ``x`` falls.
    """
    v_squared_minus_quarter = dd_add_float(two_product(v, v), -0.25)
    a = v_squared_minus_quarter
    b = dd_mul_float(two_sum(x, 1.0), 2.0)
    one = DoubleDouble(1.0, 0.0)
    d = dd_div(one, b)
    delta = d
    fraction = d
    previous, current = DoubleDouble(0.0, 0.0), one
    c = DoubleDouble(-a.hi, -a.lo)
    q_sum = c
    term = dd_mul(q_sum, delta)
    s = dd_add_float(term, 1.0)
    k = 1.0
    while abs(term.hi) > RELATIVE_TOLERANCE * abs(s.hi):
        k += 1.0
        a = dd_add_float(a, -2.0 * (k - 1.0))
        previous, current = current, dd_div(dd_sub(previous, dd_mul(b, current)), a)
        b = dd_add_float(b, 2.0)
        d = dd_div(one, dd_add(b, dd_mul(a, d)))
        delta = dd_mul(delta, dd_add_float(dd_mul(b, d), -1.0))
        fraction = dd_add(fraction, delta)
        c = dd_div_float(dd_mul(c, a), -k)
        q_sum = dd_add(q_sum, dd_mul(c, current))
        term = dd_mul(q_sum, delta)
        s = dd_add(s, term)
    scaled_k = dd_div(dd_sqrt(dd_div_float(DD_PI, 2.0 * x)), s)
    ratio = dd_div_float(dd_add(two_sum(v + 0.5, x), dd_mul(v_squared_minus_quarter, fraction)), x)
    return scaled_k, dd_mul(scaled_k, ratio)
