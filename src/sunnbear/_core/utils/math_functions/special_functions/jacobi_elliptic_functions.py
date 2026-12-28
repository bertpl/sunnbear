"""This module holds Jacobi's ``sn`` and ``cn``, their quarter period ``K``, and the difference of 2 values of ``dn``.

``sn``, ``cn`` and ``dn`` are periodic functions whose form depends on a parameter ``m`` from 0 to 1. At ``m = 0``, they
are a sine, a cosine and the constant 1. As ``m`` nears 1, they change as follows:

- ``sn`` becomes a wave with ever longer and flatter crests;
- ``cn`` becomes a row of pulses that point up and down in turn, ever further apart;
- ``dn`` becomes a row of pulses that all point up. It stays positive: its lowest value is ``sqrt(1 - m)``.

The functions take the complementary parameter ``m1 = 1 - m``, not ``m``: ``m`` as a float64 cannot come closer to 1
than about 1e-16.

``K`` is the complete elliptic integral of the 1st kind, and the quarter period of ``sn`` and ``cn``; the period of
``dn`` is ``2*K``. The multiples of ``K`` are the zeros and the extrema of the functions:

- at the even multiples, ``sn`` is 0, ``cn`` is 1 or -1, and ``dn`` has its crests;
- at the odd multiples, ``sn`` is 1 or -1, ``cn`` is 0, and ``dn`` has its lowest points.

All 3 functions are computed as quotients of theta functions, except ``sn`` for a tiny ``m1``:

- ``K'`` is the quarter period of the ``sn`` whose parameter ``m`` equals ``m1``.
- Jacobi's imaginary transformation (DLMF 22.6(iv)) writes ``sn``, ``cn`` and ``dn`` with theta functions of the nome
  ``q = exp(-pi*K/K')`` at an imaginary argument (DLMF 22.2).
- For ``m1 <= 1/2``, ``K' <= K``, so ``q`` is at most ``exp(-pi)``, and a few terms of each theta series (DLMF 20.2(i))
  are enough.

  As ``m1`` nears 1, ``K'`` grows, but so slowly that ``q`` stays below 0.8 for every float64 below 1. The series then
  need a few more terms, and those of ``theta_4`` cancel in part, which costs up to 4 digits.
- ``x`` is reduced to its offset from the nearest multiple of ``K``, which keeps the theta functions' argument small
  enough for every term to shrink fast.

  Next to an odd multiple, the functions follow from their values at the same offset from 0 (DLMF 22.4(iii)). Next to
  each zero, ``sn`` and ``cn`` are then a product with the factor ``theta_1``, so no terms cancel there.

For ``m1 < _LOWEST_M1_OF_THETA_FUNCTIONS``, `jacobi_sn` needs no theta functions: between 2 neighboring crests, ``sn``
equals ``tanh`` of the offset from the zero between them, to float64 accuracy (DLMF 22.10.7), with a sign that
alternates from one zero to the next.

``cn`` and ``dn`` are close to ``1/cosh`` around their crests, but halfway to the next multiple of ``K``, they differ
from ``1/cosh`` by about ``sqrt(m1)/4``, relatively (DLMF 22.10.8 and 22.10.9). They are therefore computed from the
theta functions for every ``m1``.

The addition theorem of ``dn`` (DLMF 22.8.3) writes the difference of 2 of its values as a product, so no terms cancel
next to the zeros of the difference.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/22).
"""

import math

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_mul,
    dd_sqrt,
    two_sum,
)

from .nearest_multiple import nearest_multiple_index_and_offset

# `jacobi_sn` is verified up to this m1.
_HIGHEST_M1_OF_SN = 0.5
# Below this m1, sn differs from tanh by at most m1/4, relatively.
_LOWEST_M1_OF_THETA_FUNCTIONS = 2.0**-60
# A theta series ends at the first term below this fraction of its sum, because the next terms are smaller still. For a
# tiny m1, the series then ends before the terms in which cosh would overflow.
_NEGLIGIBLE_FRACTION_OF_THETA_SERIES = 2.0**-60
# Up to this |x|, cn and dn find the nearest multiple of K without an error in its index.
_HIGHEST_ABS_X = 2.0**50


@numba.njit
def jacobi_sn(x: float, m1: float) -> float:
    """Return ``sn(x)`` for the parameter ``m = 1 - m1``, with ``0 < m1 <= 1/2``.

    The offset of ``x`` from the nearest multiple of ``K`` is computed in double-double arithmetic, with an absolute
    error of about ``1e-32*x``, so that ``sn`` keeps its relative accuracy next to a zero many periods away from 0.

    The result is NaN for ``m1`` outside ``(0, 1/2]``, and where ``x`` is infinite or NaN.

    ``x`` must be below ``2^52*K`` in magnitude: beyond that, the index of the nearest multiple of ``K`` is not exact,
    and the result can be wrong or NaN.
    """
    if not (0.0 < m1 <= _HIGHEST_M1_OF_SN and math.isfinite(x)):
        return math.nan
    if m1 < _LOWEST_M1_OF_THETA_FUNCTIONS:
        # sn is close to tanh around each zero, and changes sign from one zero to the next
        quarter_period = _quarter_period(m1)
        half_period = DoubleDouble(2.0 * quarter_period.hi, 2.0 * quarter_period.lo)
        n_half_periods, offset = nearest_multiple_index_and_offset(x, half_period)
        value = math.tanh(offset.hi)
        if n_half_periods % 2.0 == 1.0:
            return -value
        else:
            return value
    else:
        sn, _, _ = _sn_cn_dn(DoubleDouble(x, 0.0), m1, _quarter_period(m1), _quarter_period(1.0 - m1).hi)
        return sn


@numba.njit
def jacobi_cn(x: float, m1: float) -> float:
    """Return ``cn(x)`` for the parameter ``m = 1 - m1``, with ``0 < m1 < 1`` and ``|x| <= 2^50``.

    The zeros are the odd multiples of ``K``. The offset of ``x`` from the nearest multiple of ``K`` is computed in
    double-double arithmetic, with an absolute error of about ``1e-32*x``, so that ``cn`` keeps its relative accuracy
    next to a zero many periods away from 0.

    For ``m1`` below about 2^-960, the offset's error is larger, up to about ``1e-25*x`` at 2^-1000.

    The relative error of ``cn`` is at most 2e-13 up to ``m1 = 1 - 2^-30``, and 1e-12 for an ``m1`` even closer to 1.

    The result is NaN for ``m1`` outside ``(0, 1)``, for ``|x|`` above 2^50, and for NaN.
    """
    if not (0.0 < m1 < 1.0 and abs(x) <= _HIGHEST_ABS_X):
        return math.nan
    _, cn, _ = _sn_cn_dn(DoubleDouble(x, 0.0), m1, _quarter_period(m1), _quarter_period(1.0 - m1).hi)
    return cn


@numba.njit
def jacobi_dn_difference(x: float, offset: float, r: float, m1: float) -> float:
    """Return ``dn(x) - dn(r)`` for ``offset = x - r`` and the parameter ``m = 1 - m1``, with ``0 < m1 < 1``.

    The difference is 0 where ``x - r`` or ``x + r`` is an even multiple of ``K``. It keeps its relative accuracy next
    to all of these zeros, because it is computed as a product.

    The place of a zero has an absolute error of about ``1e-32*(|x| + |r|)``. For ``m1`` below about 2^-960, that error
    is larger, up to about ``1e-25*(|x| + |r|)`` at 2^-1000.

    The relative error of the difference is at most 2e-13 up to ``m1 = 1 - 2^-30``, and 1e-12 for an ``m1`` even closer
    to 1.

    For ``0 < x <= K``, the function uses the given ``offset``, because the caller may know it more precisely than ``x``
    and ``r`` give it. Elsewhere, it takes the exact ``x - r``, which need not be a float64.

    The result is NaN for ``m1`` outside ``(0, 1)``, for ``|x|``, ``|offset|`` or ``|r|`` above 2^50, and for NaN.
    """
    are_locations_valid = abs(x) <= _HIGHEST_ABS_X and abs(offset) <= _HIGHEST_ABS_X and abs(r) <= _HIGHEST_ABS_X
    if not (0.0 < m1 < 1.0 and are_locations_valid):
        return math.nan
    quarter_period = _quarter_period(m1)
    complementary_quarter_period = _quarter_period(1.0 - m1).hi
    # the addition theorem at x = u + v and r = u - v, with u the midpoint of x and r, and v half their difference
    if 0.0 < x <= quarter_period.hi:
        v = DoubleDouble(0.5 * offset, 0.0)
        u = two_sum(r, v.hi)
    else:
        x_minus_r, x_plus_r = two_sum(x, -r), two_sum(x, r)
        v = DoubleDouble(0.5 * x_minus_r.hi, 0.5 * x_minus_r.lo)
        u = DoubleDouble(0.5 * x_plus_r.hi, 0.5 * x_plus_r.lo)
    sn_u, cn_u, _ = _sn_cn_dn(u, m1, quarter_period, complementary_quarter_period)
    sn_v, cn_v, dn_v = _sn_cn_dn(v, m1, quarter_period, complementary_quarter_period)
    # this denominator equals the theorem's 1 - m*sn(u)^2*sn(v)^2, which cancels where both values of sn are close to 1
    denominator = cn_u * cn_u + (sn_u * dn_v) * (sn_u * dn_v)
    # the division comes before the product of 2 values of cn, which could underflow
    return -2.0 * (1.0 - m1) * sn_u * sn_v * (cn_u / denominator) * cn_v


@numba.njit
def jacobi_quarter_period(m1: float) -> float:
    """Return ``K``, the quarter period of ``sn`` and ``cn``, for ``m = 1 - m1``: NaN for ``m1`` outside ``(0, 1)``.

    ``dn`` has the period ``2*K``.
    """
    if not 0.0 < m1 < 1.0:
        return math.nan
    else:
        return _quarter_period(m1).hi


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _quarter_period(m1: float) -> DoubleDouble:
    """Return ``K = (pi/2)/M(1, sqrt(m1))`` for ``0 < m1 <= 1``, with ``M`` the arithmetic-geometric mean (DLMF 19.8.5).

    Each pass replaces 2 numbers, at first 1 and ``sqrt(m1)``, by their arithmetic and their geometric mean, until the 2
    numbers agree to about half the digits of a double-double. A pass doubles the number of digits on which the 2
    numbers agree, so 1 more mean gives all digits.
    """
    a, g = DoubleDouble(1.0, 0.0), dd_sqrt(DoubleDouble(m1, 0.0))
    while a.hi - g.hi > 2.0**-52 * a.hi:
        total = dd_add(a, g)
        a, g = DoubleDouble(0.5 * total.hi, 0.5 * total.lo), dd_sqrt(dd_mul(a, g))
    return dd_div(DD_PI, dd_add(a, g))


@numba.njit
def _sn_cn_dn(
    x: DoubleDouble, m1: float, quarter_period: DoubleDouble, complementary_quarter_period: float
) -> tuple[float, float, float]:
    """Return ``sn(x)``, ``cn(x)`` and ``dn(x)`` for ``m = 1 - m1``, from ``K`` and ``K'``."""
    n_quarter_periods, offset = nearest_multiple_index_and_offset(x.hi, quarter_period)
    offset = dd_add_float(offset, x.lo)
    minus_log_q = math.pi * quarter_period.hi / complementary_quarter_period
    # w is the size of the theta functions' imaginary argument
    w = 0.5 * math.pi * offset.hi / complementary_quarter_period
    theta_1, theta_2 = _theta_1_and_theta_2_at_imaginary_argument(w, minus_log_q)
    theta_3, theta_4 = _theta_3_and_theta_4_at_imaginary_argument(w, minus_log_q)
    _, theta_2_at_0 = _theta_1_and_theta_2_at_imaginary_argument(0.0, minus_log_q)
    theta_3_at_0, theta_4_at_0 = _theta_3_and_theta_4_at_imaginary_argument(0.0, minus_log_q)
    # dividing by the quotients at 0 makes sn and cn exactly 1 or -1 on their crests, and dn exactly 1
    if n_quarter_periods % 2.0 == 0.0:
        sn = theta_1 / theta_2 / (theta_4_at_0 / theta_3_at_0)
        cn = theta_4 / theta_2 / (theta_4_at_0 / theta_2_at_0)
        dn = theta_3 / theta_2 / (theta_3_at_0 / theta_2_at_0)
    else:
        # with s the offset, sn(K + s) = cn(s)/dn(s), cn(K + s) = -sqrt(m1)*sn(s)/dn(s) and dn(K + s) = sqrt(m1)/dn(s)
        sn = theta_4 / theta_3 / (theta_4_at_0 / theta_3_at_0)
        cn = -math.sqrt(m1) * (theta_1 / theta_3) * (theta_3_at_0 / theta_4_at_0) * (theta_3_at_0 / theta_2_at_0)
        dn = math.sqrt(m1) * (theta_2 / theta_3) * (theta_3_at_0 / theta_2_at_0)
    # a shift of x by 2*K changes the signs of sn and cn
    if n_quarter_periods % 4.0 >= 2.0:
        return -sn, -cn, dn
    else:
        return sn, cn, dn


@numba.njit
def _theta_1_and_theta_2_at_imaginary_argument(w: float, minus_log_q: float) -> tuple[float, float]:
    """Return ``-i*theta_1(i*w)`` and ``theta_2(i*w)`` for the nome ``q``, both divided by ``2*q^(1/4)``.

    The series are those of DLMF 20.2.1 and 20.2.2.
    """
    theta_1, theta_2 = math.sinh(w), math.cosh(w)
    sign = 1.0
    theta_2_term = math.inf
    n = 0
    while theta_2_term > _NEGLIGIBLE_FRACTION_OF_THETA_SERIES * theta_2:
        n += 1
        sign = -sign
        power_of_q = math.exp(-n * (n + 1) * minus_log_q)
        theta_2_term = power_of_q * math.cosh((2 * n + 1) * w)
        theta_1 += sign * power_of_q * math.sinh((2 * n + 1) * w)
        theta_2 += theta_2_term
    return theta_1, theta_2


@numba.njit
def _theta_3_and_theta_4_at_imaginary_argument(w: float, minus_log_q: float) -> tuple[float, float]:
    """Return ``theta_3(i*w)`` and ``theta_4(i*w)`` for the nome ``q``, from the series of DLMF 20.2.3 and 20.2.4."""
    theta_3, theta_4 = 1.0, 1.0
    sign = 1.0
    term = math.inf
    n = 0
    while term > _NEGLIGIBLE_FRACTION_OF_THETA_SERIES * theta_3:
        n += 1
        sign = -sign
        term = 2.0 * math.exp(-n * n * minus_log_q) * math.cosh(2 * n * w)
        theta_3 += term
        theta_4 += sign * term
    return theta_3, theta_4
