"""This module holds Miller's backward recurrence for the Bessel function of the 1st kind, in double-double arithmetic.

The recurrence of DLMF 10.6.1 runs down from a high order and gives values proportional to ``J_v(x)``, ``J_(v+1)(x)``
and so on; the sum of DLMF 10.23.15 normalizes them.

Next to a zero, the value is the difference of 2 nearly equal terms of the recurrence, and double-double arithmetic
keeps the relative accuracy of that difference.

Sources:

- Boost.Math's ``struve.hpp``, for the choice of the start order;
- the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/10).
"""
# The start order, the recurrence and its normalization are ported from C++ code under the Boost Software License 1.0,
# (C) Copyright Nick Thompson 2026; THIRD_PARTY_NOTICES.md holds that code's copyright and license notice.

import math

import numba
import numpy as np

from sunnbear._core.utils.double_double import DoubleDouble, dd_add, dd_div, dd_div_float, dd_mul, dd_sub, two_sum
from sunnbear._core.utils.math_functions.special_functions.gamma import reciprocal_gamma_of_sum

# A growth of 1e34 leaves the relative error of Miller's recurrence below double-double accuracy.
_MILLER_REQUIRED_GROWTH = 1e34
_MILLER_EXTRA_ORDERS = 20
_MILLER_LARGEST_VALUE = 1e200
_MILLER_RESCALING = 2.0**-600


@numba.njit
def miller_recurrence_values(
    v: float, x: float, needed_order: int
) -> tuple[np.ndarray, np.ndarray, DoubleDouble, float]:
    """Return ``f_hi``, ``f_lo``, ``S`` and ``factor`` with ``J_(v+k)(x) = factor*f_k/S``, for ``x > 0``.

    ``f_k`` is the double-double of ``f_hi[k]`` and ``f_lo[k]``, accurate for ``k`` up to ``needed_order + 1``, and
    ``factor`` is ``(x/2)^v/Gamma(1 + v)``. The caller applies ``S`` and ``factor`` with `normalize_miller_value`,
    because a function that combines several ``f_k`` keeps its relative accuracy next to a zero only if it applies ``S``
    and ``factor`` last.
    """
    start_order = _miller_start_order(v, x, needed_order)
    f_hi, f_lo = miller_backward_recurrence(v, x, start_order)
    s = _miller_normalization(v, f_hi, f_lo, start_order)
    factor = math.pow(0.5 * x, v) * reciprocal_gamma_of_sum(v, 1.0)
    return f_hi, f_lo, s, factor


@numba.njit
def normalize_miller_value(f: DoubleDouble, s: DoubleDouble, factor: float) -> float:
    """Return ``factor*f/S``, with ``S`` and ``factor`` from `miller_recurrence_values`.

    ``f`` is a value ``f_k``, or a combination of several of them.
    """
    ratio = dd_div(f, s)
    return factor * ratio.hi + factor * ratio.lo


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _miller_start_order(v: float, x: float, needed_order: int) -> int:
    """Return the order ``k`` at which Miller's recurrence for the orders ``v + k`` starts.

    The forward recurrence ``p_(k+1) = 2*(v + k + 1)/x*p_k - p_(k-1)``, from ``p_0 = 1`` and ``p_(-1) = 0``, grows as
    ``Y_(v+k)/J_(v+k)``, and the relative error of Miller's recurrence at an order ``k`` is about ``|p_k/p_start|``,
    with ``p_start`` the value of ``p`` at the start order. The loop runs until ``|p|`` exceeds
    `_MILLER_REQUIRED_GROWTH` times the largest ``|p|`` up to the order ``needed_order + 1``, then adds
    `_MILLER_EXTRA_ORDERS` orders.

    The loop is the forward recurrence that Boost.Math's ``struve.hpp`` runs in its function ``neumann_series`` to
    choose its start order; it stops at a growth that reaches double-double accuracy, where Boost.Math stops at
    float64's machine epsilon.
    """
    p_previous = 0.0
    p = 1.0
    p_largest = 1.0
    k = 0
    while k <= needed_order + 1 or abs(p) <= _MILLER_REQUIRED_GROWTH * p_largest:
        p_previous, p = p, 2.0 * (v + k + 1.0) / x * p - p_previous
        k += 1
        if k <= needed_order + 1:
            p_largest = max(p_largest, abs(p))
    return k + _MILLER_EXTRA_ORDERS


@numba.njit
def miller_backward_recurrence(v: float, x: float, start_order: int) -> tuple[np.ndarray, np.ndarray]:
    """Return the ``hi`` and ``lo`` parts of values ``f_k`` proportional to ``J_(v+k)(x)``, up to ``start_order``.

    The recurrence ``f_(k-1) = 2*(v + k)/x*f_k - f_(k+1)`` (DLMF 10.6.1) runs from ``f_(start_order+1) = 0`` and
    ``f_(start_order) = 1`` down to ``f_0``, in double-double. Whenever a value exceeds `_MILLER_LARGEST_VALUE`, every
    value computed so far is scaled by `_MILLER_RESCALING`.
    """
    f_hi = np.zeros(start_order + 2)
    f_lo = np.zeros(start_order + 2)
    f_hi[start_order] = 1.0
    two_over_x = dd_div_float(DoubleDouble(2.0, 0.0), x)
    for k in range(start_order, 0, -1):
        coefficient = dd_mul(two_sum(v, float(k)), two_over_x)
        f = dd_sub(dd_mul(coefficient, DoubleDouble(f_hi[k], f_lo[k])), DoubleDouble(f_hi[k + 1], f_lo[k + 1]))
        f_hi[k - 1] = f.hi
        f_lo[k - 1] = f.lo
        if abs(f.hi) > _MILLER_LARGEST_VALUE:
            for i in range(k - 1, start_order + 2):
                f_hi[i] *= _MILLER_RESCALING
                f_lo[i] *= _MILLER_RESCALING
    return f_hi, f_lo


@numba.njit
def _miller_normalization(v: float, f_hi: np.ndarray, f_lo: np.ndarray, start_order: int) -> DoubleDouble:
    """Return the double-double ``S`` with ``J_(v+k)(x) = (x/2)^v/Gamma(1 + v)*f_k/S``.

    ``S`` follows from DLMF 10.23.15, ``(x/2)^v = sum over j of (v + 2*j)*Gamma(v + j)/j!*J_(v+2*j)(x)``, divided by
    ``Gamma(1 + v)``: ``S = f_0 + sum over j >= 1 of (v + 2*j)*(v + 1)_(j-1)/j!*f_(2*j)``.
    """
    s = DoubleDouble(f_hi[0], f_lo[0])
    pochhammer_over_factorial = DoubleDouble(1.0, 0.0)
    j = 1
    while 2 * j <= start_order + 1:
        weight = dd_mul(two_sum(v, 2.0 * j), pochhammer_over_factorial)
        s = dd_add(s, dd_mul(weight, DoubleDouble(f_hi[2 * j], f_lo[2 * j])))
        pochhammer_over_factorial = dd_div_float(dd_mul(pochhammer_over_factorial, two_sum(v, float(j))), j + 1.0)
        j += 1
    return s
