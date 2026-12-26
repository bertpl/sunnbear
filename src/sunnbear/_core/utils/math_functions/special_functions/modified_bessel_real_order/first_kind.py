"""This module holds the modified Bessel function of the 1st kind of real order, ``I_nu(x)``.

``I_nu(x)`` increases for ``x > 0``: it starts as ``(x/2)^nu/Gamma(nu + 1)``, and is about ``exp(x)/sqrt(2*pi*x)`` for a
large ``x``.

`bessel_iv` computes ``I_nu(x)`` in 1 of 3 regimes, depending on ``x``:

- **power series,** for ``x <= 30``: the series of DLMF 10.25.2, whose terms are all positive;
- **Hankel's expansion** (DLMF 10.40.5), from ``max(30, nu^2/2 + 25)`` on;
- **Wronskian,** in between: ``I_nu*K_(nu+1) + I_(nu+1)*K_nu = 1/x`` (DLMF 10.28.2) gives ``I_nu`` from ``K_nu``,
  ``K_(nu+1)`` and ``I_nu/I_(nu+1)``, which a continued fraction gives.

`bessel_iv_difference` computes ``I_nu(y) - I_nu(r)`` without cancellation next to ``y = r``.

`bessel_iv` takes 1 to 11 microseconds per value.

Sources:

- Boost.Math's ``bessel_ik.hpp``, for the continued fraction and the use of the Wronskian;
- the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/10).
"""
# The continued fraction in `_ratio_of_bessel_iv_to_iv_of_next_order` is ported from C++ code under the Boost Software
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
from .second_kind import bessel_kv_scaled_and_kv_scaled_of_next_order
from .taylor_series import difference_by_taylor_series, is_within_taylor_series_range
from .temme_g1_and_g2 import temme_g1_and_g2

_POWER_SERIES_MAX_X = 30.0


@numba.njit
def bessel_iv(nu: float, x: float) -> float:
    """Return ``I_nu(x)`` for a real order ``nu`` from 0 to 100 and ``x >= 0``.

    The result is within 2 ulps of the exact value where that value is above about 1e-290. It is infinite where
    ``I_nu(x)`` overflows, and 0 where it underflows. It is NaN for a negative ``x``, for an order outside ``[0, 100]``,
    where the accuracy is not verified, and for NaN.

    An ``x`` equal to the smallest float above 0 counts as 0, because the function computes with ``x/2``, which then
    rounds to 0.
    """
    if not (0.0 <= nu <= LARGEST_ORDER and x >= 0.0):
        return math.nan
    else:
        return _bessel_iv_of_nonnegative_x(nu, x)


@numba.njit
def bessel_iv_difference(nu: float, y: float, u: float, r: float) -> float:
    """Return ``I_nu(y) - I_nu(r)`` for ``y >= 0`` and ``r > 0``, with full precision next to ``y = r``.

    `u` is ``y - r``, which the caller computes with full precision next to ``y = r``. Next to ``y = r``, the function
    sums the Taylor series of ``I_nu`` about ``r``, without its constant term; elsewhere, it subtracts the 2 values of
    ``I_nu``.

    The subtraction loses precision only for an order close to 0 where ``y`` and ``r`` are both far below 1, because
    ``I_nu`` is then nearly constant, so the 2 values cancel.

    The result is NaN where `bessel_iv` is NaN at ``y`` or ``r``, where `bessel_iv` overflows at both, and where ``r``
    is 0.
    """
    if not (0.0 <= nu <= LARGEST_ORDER and r > 0.0):
        return math.nan
    elif is_within_taylor_series_range(nu, u, r):
        value_at_r = _bessel_iv_of_nonnegative_x(nu, r)
        derivative_at_r = _bessel_iv_of_nonnegative_x(nu + 1.0, r) + nu / r * value_at_r  # DLMF 10.29.2
        return difference_by_taylor_series(nu, u, r, value_at_r, derivative_at_r)
    else:
        return bessel_iv(nu, y) - bessel_iv(nu, r)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _bessel_iv_of_nonnegative_x(nu: float, x: float) -> float:
    """Return ``I_nu(x)`` for ``x >= 0`` and an order ``nu`` from 0 to 101, by 1 of the regimes in the module docstring.

    The orders up to 101 serve `bessel_iv_difference`, which needs ``I_(nu+1)``.
    """
    # half of the smallest float above 0 rounds to 0, whose logarithm the power series cannot take
    if 0.5 * x == 0.0:
        if nu == 0.0:
            return 1.0
        else:
            return 0.0
    elif x <= _POWER_SERIES_MAX_X:
        return _bessel_iv_by_power_series(nu, x)
    elif x > LARGEST_EVALUATED_X:
        return math.inf
    elif x < 0.5 * nu * nu + 25.0:
        return _bessel_iv_by_wronskian(nu, x)
    else:
        return _bessel_iv_by_hankel_expansion(nu, x)


@numba.njit
def _bessel_iv_by_power_series(nu: float, x: float) -> float:
    """Return ``I_nu(x)`` for ``0 < x <= _POWER_SERIES_MAX_X`` from its power series (DLMF 10.25.2).

    The result is ``(x/2)^nu/Gamma(nu + 1)`` times the sum over ``k >= 0`` of
    ``(x^2/4)^k/(k!*(nu + 1)*...*(nu + k))``. With ``nu = n + v`` and ``|v| <= 1/2``,
    ``Gamma(nu + 1) = Gamma(1 + v)*(v + 1)*...*(v + n)``.
    """
    # --- (x/2)^nu/Gamma(nu + 1) -----------------
    n = math.floor(nu + 0.5)
    v = nu - n
    g1, g2 = temme_g1_and_g2(v)
    reciprocal_gamma_of_1_plus_v = dd_sub(g2, dd_mul_float(g1, v))
    product = DoubleDouble(1.0, 0.0)
    for j in range(1, n + 1):
        product = dd_mul(product, two_sum(v, float(j)))
    power = dd_exp(dd_mul_float(dd_log(DoubleDouble(0.5 * x, 0.0)), nu))
    prefactor = dd_mul(power, dd_div(reciprocal_gamma_of_1_plus_v, product))
    # --- the sum --------------------------------
    quarter_x_squared = two_product(0.5 * x, 0.5 * x)
    term = DoubleDouble(1.0, 0.0)
    total = term
    k = 1.0
    while term.hi > RELATIVE_TOLERANCE * total.hi:
        term = dd_div(dd_mul(term, quarter_x_squared), dd_mul_float(two_sum(nu, k), k))
        total = dd_add(total, term)
        k += 1.0
    return dd_mul(prefactor, total).hi


@numba.njit
def _bessel_iv_by_hankel_expansion(nu: float, x: float) -> float:
    """Return ``I_nu(x)`` for ``x >= max(30, nu^2/2 + 25)`` from Hankel's expansion (DLMF 10.40.5).

    The result is ``exp(x)/sqrt(2*pi*x)`` times the sum over ``k >= 0`` of ``(-1)^k*a_k(nu)/x^k``, with ``a_k`` of DLMF
    10.17.1. The series diverges, but for these ``x`` its terms shrink below `RELATIVE_TOLERANCE` before they start to
    grow. The function leaves out the expansion's part with ``exp(-x)``, which is below 2e-26 of the result.
    """
    four_nu_squared = two_product(2.0 * nu, 2.0 * nu)
    term = DoubleDouble(1.0, 0.0)
    total = term
    k = 1.0
    while abs(term.hi) > RELATIVE_TOLERANCE * total.hi:
        numerator = dd_add_float(four_nu_squared, -((2.0 * k - 1.0) ** 2))
        term = dd_div(dd_mul(term, numerator), two_product(-8.0 * k, x))
        total = dd_add(total, term)
        k += 1.0
    return times_exponential(dd_div(total, dd_sqrt(dd_mul_float(DD_PI, 2.0 * x))), x)


# ==================================================================================================
#  Helpers: the Wronskian
# ==================================================================================================
@numba.njit
def _bessel_iv_by_wronskian(nu: float, x: float) -> float:
    """Return ``I_nu(x)`` for ``x > _POWER_SERIES_MAX_X`` from the Wronskian of ``I_nu`` and ``K_nu`` (DLMF 10.28.2).

    With ``g = I_nu(x)/I_(nu+1)(x)``, the Wronskian gives ``I_nu(x) = 1/(x*(K_(nu+1)(x) + K_nu(x)/g))``.

    The function computes ``exp(x)*K`` for both orders, because ``K`` itself underflows for a large ``x``. The quotient
    is then ``exp(-x)*I_nu(x)``, so the function multiplies it by ``exp(x)``.
    """
    scaled_k, scaled_k_next = bessel_kv_scaled_and_kv_scaled_of_next_order(nu, x)
    g = _ratio_of_bessel_iv_to_iv_of_next_order(nu, x)
    denominator = dd_mul_float(dd_add(scaled_k_next, dd_div(scaled_k, g)), x)
    return times_exponential(dd_div(DoubleDouble(1.0, 0.0), denominator), x)


@numba.njit
def _ratio_of_bessel_iv_to_iv_of_next_order(nu: float, x: float) -> DoubleDouble:
    """Return ``I_nu(x)/I_(nu+1)(x)`` for ``x > 0`` from a continued fraction, by Lentz's method.

    The continued fraction is ``b_1 + 1/(b_2 + 1/(b_3 + ...))`` with ``b_k = 2*(nu + k)/x`` (DLMF 10.33.1). The function
    ports Boost.Math's function ``CF1_ik`` of ``bessel_ik.hpp``, which gives the reciprocal. Every ``b_k`` is positive,
    so no step divides by 0.
    """
    two_over_x = dd_div_float(DoubleDouble(2.0, 0.0), x)
    one = DoubleDouble(1.0, 0.0)
    fraction = dd_mul(two_sum(nu, 1.0), two_over_x)
    c = fraction
    d = DoubleDouble(0.0, 0.0)
    k = 2.0
    is_converged = False
    while not is_converged:
        b = dd_mul(two_sum(nu, k), two_over_x)
        c = dd_add(b, dd_div(one, c))
        d = dd_div(one, dd_add(b, d))
        step_ratio = dd_mul(c, d)
        fraction = dd_mul(fraction, step_ratio)
        is_converged = abs((step_ratio.hi - 1.0) + step_ratio.lo) <= RELATIVE_TOLERANCE
        k += 1.0
    return fraction
