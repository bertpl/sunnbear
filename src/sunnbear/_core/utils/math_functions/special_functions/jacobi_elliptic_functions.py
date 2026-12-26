"""This module holds the Jacobi elliptic function ``sn`` and its quarter period ``K``.

``sn`` is a periodic function whose form depends on a parameter ``m`` from 0 to 1: a sine at ``m = 0``, and a wave with
ever longer and flatter crests as ``m`` nears 1.

The functions take the complementary parameter ``m1 = 1 - m``, not ``m``: ``m`` as a float64 cannot come closer to 1
than about 1e-16.

``K`` is the complete elliptic integral of the 1st kind. The zeros of ``sn`` are the even multiples of ``K``, and its
crests, where ``sn`` is 1 or -1, are the odd multiples.

For ``m1 >= _LOWEST_M1_OF_THETA_FUNCTIONS``, `jacobi_sn` computes a quotient of theta functions:

- ``K'`` is the quarter period of the ``sn`` whose parameter ``m`` equals ``m1``, so for ``m1 <= 1/2``, ``K' <= K``.
- Jacobi's imaginary transformation (DLMF 22.6(iv)) writes ``sn`` with theta functions of the nome
  ``q = exp(-pi*K/K')`` at an imaginary argument (DLMF 22.2). As ``q`` is at most ``exp(-pi)``, a few terms of each
  theta series (DLMF 20.2(i)) are enough.
- ``x`` is reduced to its offset from the nearest multiple of ``K``, which keeps the theta functions' argument small
  enough for every term to shrink fast.

For a smaller ``m1``, ``sn`` between 2 neighboring crests equals ``tanh`` of the offset from the zero between them, to
float64 accuracy (DLMF 22.10.7), with a sign that alternates from one zero to the next.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/22).
"""

import math

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_add,
    dd_div,
    dd_mul,
    dd_mul_float,
    dd_sqrt,
    dd_sub,
)

# Up to this m1, K' <= K, so the nome q is at most exp(-pi), and a few terms of each theta series are enough.
_HIGHEST_M1 = 0.5
# Below this m1, sn differs from tanh by at most m1/4, relatively.
_LOWEST_M1_OF_THETA_FUNCTIONS = 2.0**-60
# The terms of a theta series beyond this number are below 1e-19 times the sum, for q up to exp(-pi).
_N_TERMS_OF_THETA_SERIES = 4


@numba.njit
def jacobi_sn(x: float, m1: float) -> float:
    """Return ``sn(x)`` for the parameter ``m = 1 - m1``, with ``0 < m1 <= 1/2``.

    The offset of ``x`` from the nearest multiple of ``K`` is computed in double-double arithmetic, with an absolute
    error of about ``1e-32*x``, so that ``sn`` keeps its relative accuracy next to a zero many periods away from 0.

    The result is NaN for ``m1`` outside ``(0, 1/2]``, and where ``x`` is infinite or NaN.
    """
    if not (0.0 < m1 <= _HIGHEST_M1 and math.isfinite(x)):
        return math.nan
    quarter_period = _quarter_period(m1)
    if m1 < _LOWEST_M1_OF_THETA_FUNCTIONS:
        # sn is close to tanh around each zero, and changes sign from one zero to the next
        half_period = DoubleDouble(2.0 * quarter_period.hi, 2.0 * quarter_period.lo)
        n_half_periods, offset = _nearest_multiple_index_and_offset(x, half_period)
        value = math.tanh(offset)
        needs_negation = n_half_periods % 2.0 == 1.0
    else:
        n_quarter_periods, offset = _nearest_multiple_index_and_offset(x, quarter_period)
        complementary_quarter_period = _quarter_period(1.0 - m1).hi
        minus_log_q = math.pi * quarter_period.hi / complementary_quarter_period
        # w is the size of the theta functions' imaginary argument
        w = 0.5 * math.pi * offset / complementary_quarter_period
        # the nearest multiple of K is a zero of sn if it is even, and a crest if it is odd
        if n_quarter_periods % 2.0 == 0.0:
            ratio = _theta_1_to_theta_2_ratio_at_imaginary_argument(w, minus_log_q)
        else:
            ratio = _theta_4_to_theta_3_ratio_at_imaginary_argument(w, minus_log_q)
        # this factor makes sn exactly 1 or -1 on the crests
        value = ratio / _theta_4_to_theta_3_ratio_at_imaginary_argument(0.0, minus_log_q)
        # sn(x + 2*K) = -sn(x)
        needs_negation = n_quarter_periods % 4.0 >= 2.0
    if needs_negation:
        return -value
    else:
        return value


@numba.njit
def jacobi_sn_quarter_period(m1: float) -> float:
    """Return the quarter period ``K`` of ``sn`` for ``m = 1 - m1``: NaN for ``m1`` outside ``(0, 1/2]``."""
    if not 0.0 < m1 <= _HIGHEST_M1:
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
def _nearest_multiple_index_and_offset(x: float, spacing: DoubleDouble) -> tuple[float, float]:
    """Return the integer ``n`` with ``n*spacing`` nearest to ``x``, as a float, and the offset ``x - n*spacing``."""
    n = math.floor(x / spacing.hi + 0.5) * 1.0
    return n, dd_sub(DoubleDouble(x, 0.0), dd_mul_float(spacing, n)).hi


@numba.njit
def _theta_1_to_theta_2_ratio_at_imaginary_argument(w: float, minus_log_q: float) -> float:
    """Return ``-i*theta_1(i*w)/theta_2(i*w)`` for the nome ``q``, from the series of DLMF 20.2.1 and 20.2.2."""
    numerator, denominator = math.sinh(w), math.cosh(w)
    sign = 1.0
    for n in range(1, _N_TERMS_OF_THETA_SERIES + 1):
        sign = -sign
        power_of_q = math.exp(-n * (n + 1) * minus_log_q)
        numerator += sign * power_of_q * math.sinh((2 * n + 1) * w)
        denominator += power_of_q * math.cosh((2 * n + 1) * w)
    return numerator / denominator


@numba.njit
def _theta_4_to_theta_3_ratio_at_imaginary_argument(w: float, minus_log_q: float) -> float:
    """Return ``theta_4(i*w)/theta_3(i*w)`` for the nome ``q``, from the series of DLMF 20.2.3 and 20.2.4."""
    numerator, denominator = 1.0, 1.0
    sign = 1.0
    for n in range(1, _N_TERMS_OF_THETA_SERIES + 1):
        sign = -sign
        term = 2.0 * math.exp(-n * n * minus_log_q) * math.cosh(2 * n * w)
        numerator += sign * term
        denominator += term
    return numerator / denominator
