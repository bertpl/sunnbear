"""This module holds Owen's T function.

``T(h, a)`` is the integral of ``exp(-h^2*(1 + x^2)/2)/(1 + x^2)`` over ``x`` from 0 to ``a``, divided by ``2*pi``.
It is even in ``h`` and odd in ``a``, and the CDF of the skew normal distribution is a normal CDF minus ``2*T``.

The function follows the algorithm of Patefield and Tandy. It first maps its arguments to ``h >= 0`` and
``0 <= a <= 1``. On that range it has 6 methods:

- 4 series;
- a quadrature;
- the closed form at ``a = 1`` with a correction.

A table picks the method and its number of terms from the region in which ``(h, a)`` lies.

References:
    M. Patefield and D. Tandy (2000), "Fast and accurate calculation of Owen's T function", Journal of Statistical
    Software 5(5), 1-25, https://doi.org/10.18637/jss.v005.i05.
"""

# `owens_t` and its helpers are ported from C++ code under the Boost Software License 1.0, © 2012 Benjamin Sobotta, as
# SciPy's developers translated it; THIRD_PARTY_NOTICES.md holds that code's copyright and license notice.

import math

import numba

from .normal_distribution import normal_cdf

_SQRT2 = math.sqrt(2.0)
_SQRT_2PI = math.sqrt(2.0 * math.pi)

# fmt: off
# `_METHOD_AND_ORDER_INDEX_BY_REGION[ia][ih]` is the index into `_METHODS` and `_ORDERS` for the region with index `ia`
# along a and `ih` along h. Region `i` along h runs up to `_H_REGION_UPPER_BOUNDS[i]`, and the last region lies above
# `_H_REGION_UPPER_BOUNDS[-1]`; likewise along a, with `_A_REGION_UPPER_BOUNDS`.
_METHOD_AND_ORDER_INDEX_BY_REGION = (
    (0, 0, 1, 12, 12, 12, 12, 12, 12, 12, 12, 15, 15, 15, 8),
    (0, 1, 1, 2, 2, 4, 4, 13, 13, 14, 14, 15, 15, 15, 8),
    (1, 1, 2, 2, 2, 4, 4, 14, 14, 14, 14, 15, 15, 15, 9),
    (1, 1, 2, 4, 4, 4, 4, 6, 6, 15, 15, 15, 15, 15, 9),
    (1, 2, 2, 4, 4, 5, 5, 7, 7, 16, 16, 16, 11, 11, 10),
    (1, 2, 4, 4, 4, 5, 5, 7, 7, 16, 16, 16, 11, 11, 11),
    (1, 2, 3, 3, 5, 5, 7, 7, 16, 16, 16, 16, 16, 11, 11),
    (1, 2, 3, 3, 5, 5, 17, 17, 17, 17, 16, 16, 16, 11, 11),
)
_H_REGION_UPPER_BOUNDS = (0.02, 0.06, 0.09, 0.125, 0.26, 0.4, 0.6, 1.6, 1.7, 2.33, 2.4, 3.36, 3.4, 4.8)
_A_REGION_UPPER_BOUNDS = (0.025, 0.09, 0.15, 0.36, 0.5, 0.9, 0.99999)
# `_METHODS[index]` is the number of the method, 1 to 6, and `_ORDERS[index]` its number of terms; methods 3, 5 and 6
# have a fixed number of terms, so their entry in `_ORDERS` is 0 and unused.
_METHODS = (1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 3, 4, 4, 4, 4, 5, 6)
_ORDERS = (2, 3, 4, 5, 7, 10, 12, 18, 10, 20, 30, 0, 4, 7, 8, 20, 0, 0)
_T3_COEFFICIENTS = (
    1.0, -1.0, 1.0, -0.9999999999999998,
    0.9999999999999839, -0.9999999999993063, 0.9999999999797337, -0.9999999995749584,
    0.9999999933226235, -0.9999999188923242, 0.9999992195143483, -0.9999939351372067,
    0.9999613559769055, -0.9997955636651394, 0.9990927896296171, -0.9965938374119182,
    0.9891001713838613, -0.9700785580406933, 0.9291143868326319, -0.8542058695956156,
    0.737965260330301, -0.585234698828374, 0.4159977761456763, -0.25882108752419436,
    0.13755358251638927, -0.060795276632595575, 0.021633768329987153, -0.005934056934551867,
    0.0011743414818332946, -0.0001489155613350369, 9.072354320794358e-06,
)
# Method 5 substitutes x = a*t in the integral that defines T, so t runs from 0 to 1: `_T5_SQUARED_NODES` holds the
# squares t^2 of the quadrature's nodes, and `_T5_WEIGHTS` its weights divided by 2*pi.
_T5_SQUARED_NODES = (
    0.35082039676451715489e-02, 0.31279042338030753740e-01, 0.85266826283219451090e-01,
    0.16245071730812277011e+00, 0.25851196049125434828e+00, 0.36807553840697533536e+00,
    0.48501092905604697475e+00, 0.60277514152618576821e+00, 0.71477884217753226516e+00,
    0.81475510988760098605e+00, 0.89711029755948965867e+00, 0.95723808085944261843e+00,
    0.99178832974629703586e+00,
)
_T5_WEIGHTS = (
    0.18831438115323502887e-01, 0.18567086243977649478e-01, 0.18042093461223385584e-01,
    0.17263829606398753364e-01, 0.16243219975989856730e-01, 0.14994592034116704829e-01,
    0.13535474469662088392e-01, 0.11886351605820165233e-01, 0.10070377242777431897e-01,
    0.81130545742299586629e-02, 0.60419009528470238773e-02, 0.38862217010742057883e-02,
    0.16793031084546090448e-02,
)
# fmt: on


# ==================================================================================================
#  Owen's T function
# ==================================================================================================
@numba.njit
def owens_t(h: float, a: float) -> float:
    """Return Owen's T function ``T(h, a)`` for any real ``h`` and ``a``, or NaN where either is NaN."""
    if math.isnan(h) or math.isnan(a):
        return math.nan
    else:
        # T is even in h
        h = abs(h)
        abs_a = abs(a)
        abs_ah = abs_a * h
        if abs_a == math.inf:
            result = 0.5 * normal_cdf(-h)
        elif h == math.inf:
            result = 0.0
        elif abs_a <= 1.0:
            result = _owens_t_of_a_up_to_1(h, abs_a, abs_ah)
        elif abs_ah <= 0.67:
            # for |a| > 1, T(h, a) is computed from T(a*h, 1/a); this branch's formula is built from erf and keeps its
            # precision for a small a*h, and the next branch's formula is built from erfc and keeps it for a large a*h
            normh = math.erf(h / _SQRT2) / 2.0
            normah = math.erf(abs_ah / _SQRT2) / 2.0
            result = 0.25 - normh * normah - _owens_t_of_a_up_to_1(abs_ah, 1.0 / abs_a, h)
        else:
            normh = normal_cdf(-h)
            normah = normal_cdf(-abs_ah)
            result = (normh + normah) / 2.0 - normh * normah - _owens_t_of_a_up_to_1(abs_ah, 1.0 / abs_a, h)
        # T is odd in a
        if a < 0.0:
            return -result
        else:
            return result


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _owens_t_of_a_up_to_1(h: float, a: float, ah: float) -> float:
    """Return ``T(h, a)`` for ``h >= 0`` and ``0 <= a <= 1``, given ``ah = a*h``.

    The caller passes ``ah``, because when `owens_t` maps ``(h, a)`` with ``a`` above 1 to ``(a*h, 1/a)``, the product
    of the new arguments is the original ``h``, which the caller holds exactly; computing it again as ``a*h`` would
    round it.
    """
    if h == 0.0:
        return math.atan(a) / math.tau
    elif a == 0.0:
        return 0.0
    elif a == 1.0:
        return normal_cdf(h) * normal_cdf(-h) / 2.0
    else:
        index = _method_and_order_index(h, a)
        method = _METHODS[index]
        m = _ORDERS[index]
        if method == 1:
            return _t1(h, a, m)
        elif method == 2:
            return _t2(h, a, ah, m)
        elif method == 3:
            return _t3(h, a, ah)
        elif method == 4:
            return _t4(h, a, m)
        elif method == 5:
            return _t5(h, a)
        else:
            return _t6(h, a)


@numba.njit
def _method_and_order_index(h: float, a: float) -> int:
    """Return the index into `_METHODS` and `_ORDERS` of the region in which ``(h, a)`` lies."""
    ih = len(_H_REGION_UPPER_BOUNDS)
    for i in range(len(_H_REGION_UPPER_BOUNDS)):
        if h <= _H_REGION_UPPER_BOUNDS[i]:
            ih = i
            break
    ia = len(_A_REGION_UPPER_BOUNDS)
    for i in range(len(_A_REGION_UPPER_BOUNDS)):
        if a <= _A_REGION_UPPER_BOUNDS[i]:
            ia = i
            break
    return _METHOD_AND_ORDER_INDEX_BY_REGION[ia][ih]


@numba.njit
def _t1(h: float, a: float, m: int) -> float:
    """Return ``T(h, a)`` by method 1 with ``m`` terms: a series in powers of ``a``, for a small ``h``."""
    j = 1
    jj = 1
    hs = -0.5 * h * h
    dhs = math.exp(hs)
    as_ = a * a
    aj = a / math.tau
    dj = math.expm1(hs)
    gj = hs * dhs
    val = math.atan(a) / math.tau
    while True:
        val += dj * aj / jj
        if m <= j:
            break
        j += 1
        jj += 2
        aj *= as_
        dj = gj - dj
        gj *= hs / j
    return val


@numba.njit
def _t2(h: float, a: float, ah: float, m: int) -> float:
    """Return ``T(h, a)`` by method 2 with ``m`` terms: a series in powers of ``1/h^2``, for a large ``h``."""
    i = 1
    maxi = 2 * m + 1
    hs = h * h
    as_ = -a * a
    y = 1.0 / hs
    val = 0.0
    vi = a * math.exp(-0.5 * ah * ah) / _SQRT_2PI
    z = math.erf(ah / _SQRT2) / 2.0 / h
    while True:
        val += z
        if maxi <= i:
            break
        z = y * (vi - i * z)
        vi *= as_
        i += 2
    return val * math.exp(-0.5 * hs) / _SQRT_2PI


@numba.njit
def _t3(h: float, a: float, ah: float) -> float:
    """Return ``T(h, a)`` by method 3: method 2's series with fixed coefficients that speed up its convergence."""
    aa = a * a
    hh = h * h
    y = 1.0 / hh
    vi = a * math.exp(-ah * ah / 2.0) / _SQRT_2PI
    zi = math.erf(ah / _SQRT2) / 2.0 / h
    result = 0.0
    for i in range(len(_T3_COEFFICIENTS)):
        result += zi * _T3_COEFFICIENTS[i]
        zi = y * ((2 * i + 1) * zi - vi)
        vi *= aa
    return result * math.exp(-hh / 2.0) / _SQRT_2PI


@numba.njit
def _t4(h: float, a: float, m: int) -> float:
    """Return ``T(h, a)`` by method 4 with ``m`` terms: a series in powers of ``a^2``, for a moderate ``h``."""
    maxi = 2 * m + 1
    hh = h * h
    naa = -a * a
    i = 1
    ai = a * math.exp(-hh * (1.0 - naa) / 2.0) / math.tau
    yi = 1.0
    result = 0.0
    while True:
        result += ai * yi
        if maxi <= i:
            break
        i += 2
        yi = (1.0 - hh * yi) / i
        ai *= naa
    return result


@numba.njit
def _t5(h: float, a: float) -> float:
    """Return ``T(h, a)`` by method 5: a Gauss quadrature of the integral that defines ``T``."""
    aa = a * a
    nhh = -0.5 * h * h
    result = 0.0
    for i in range(len(_T5_SQUARED_NODES)):
        r = 1.0 + aa * _T5_SQUARED_NODES[i]
        result += _T5_WEIGHTS[i] * math.exp(nhh * r) / r
    return result * a


@numba.njit
def _t6(h: float, a: float) -> float:
    """Return ``T(h, a)`` by method 6: the closed form at ``a = 1`` minus a correction, for an ``a`` next to 1."""
    normh = normal_cdf(-h)
    y = 1.0 - a
    r = math.atan2(y, 1.0 + a)
    result = normh * (1.0 - normh) / 2.0
    if r != 0.0:
        result -= r * math.exp(-y * h * h / (2.0 * r)) / math.tau
    return result
