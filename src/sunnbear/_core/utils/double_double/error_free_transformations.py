"""This module holds the error-free transformations: the exact sum and product of 2 float64 values as a double-double.

An error-free transformation returns the rounded result of 1 float64 operation together with its rounding error, both
as float64 values, so that their sum is the exact result. The arithmetic of double-doubles is built from them.
"""

import numba

from .double_double import DoubleDouble

# 2^27 + 1: multiplying by it splits a float64 into 2 halves of at most 26 significant bits each (Veltkamp's split).
_SPLITTER = 134217729.0
# Above this magnitude of a factor, the split's product with `_SPLITTER` can overflow; above this magnitude of a
# product, the product of the 2 factors' upper halves can overflow. `two_product` then scales the larger factor by
# `_SCALE_DOWN` first.
_LARGEST_SPLIT_FACTOR = 2.0**995
_LARGEST_SPLIT_PRODUCT = 2.0**1020
_SCALE_DOWN = 2.0**-64
_SCALE_UP = 2.0**64


@numba.njit
def two_sum(a: float, b: float) -> DoubleDouble:
    """Return ``a + b`` exactly as a double-double: ``hi`` is the rounded sum and ``lo`` its rounding error.

    This is Knuth's TwoSum, which needs no condition on the order of `a` and `b` (D. E. Knuth, The Art of Computer
    Programming, vol. 2, 3rd ed., section 4.2.2). The result is exact unless the sum overflows; then ``lo``
    is NaN.
    """
    s = a + b
    b_virtual = s - a
    return DoubleDouble(s, (a - (s - b_virtual)) + (b - b_virtual))


@numba.njit
def fast_two_sum(a: float, b: float) -> DoubleDouble:
    """Return ``a + b`` exactly as a double-double, for ``|a| >= |b|`` or ``a = 0``.

    This is Dekker's Fast2Sum, which takes 3 operations against the 6 of `two_sum`, because its condition tells which
    operand is the larger (T. J. Dekker, "A floating-point technique for extending the available precision",
    Numerische Mathematik 18 (1971) 224-242, doi:10.1007/BF01397083). Without the condition, the result need not be
    exact.
    """
    s = a + b
    return DoubleDouble(s, b - (s - a))


@numba.njit
def two_product(a: float, b: float) -> DoubleDouble:
    """Return ``a*b`` exactly as a double-double: ``hi`` is the rounded product and ``lo`` its rounding error.

    This is Dekker's TwoProduct with Veltkamp's split (Dekker 1971, doi:10.1007/BF01397083), because numba does not
    compile `math.fma`, which would give the error in 1 operation. A factor or product so large that the split would
    overflow is handled by scaling the larger factor down by a power of 2 and the result back up.

    The result is exact unless the rounding error is below the smallest subnormal float64, which can happen once the
    product of the ulps of `a` and `b` is below 2^-1074, or the product overflows; then ``lo`` is inexact or NaN.
    """
    if abs(a) <= _LARGEST_SPLIT_FACTOR and abs(b) <= _LARGEST_SPLIT_FACTOR and abs(a * b) <= _LARGEST_SPLIT_PRODUCT:
        return _dekker_product(a, b)
    elif abs(a) >= abs(b):
        scaled = _dekker_product(a * _SCALE_DOWN, b)
        return DoubleDouble(scaled.hi * _SCALE_UP, scaled.lo * _SCALE_UP)
    else:
        scaled = _dekker_product(a, b * _SCALE_DOWN)
        return DoubleDouble(scaled.hi * _SCALE_UP, scaled.lo * _SCALE_UP)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _dekker_product(a: float, b: float) -> DoubleDouble:
    """Return ``a*b`` exactly as a double-double, for factors and a product too small for the split to overflow.

    Veltkamp's split writes each factor as the sum of 2 halves of at most 26 significant bits, whose 4 products are
    exact, and the rounding error of ``a*b`` is their sum minus the rounded product, accumulated without rounding.
    """
    p = a * b
    t = _SPLITTER * a
    a_hi = t - (t - a)
    a_lo = a - a_hi
    t = _SPLITTER * b
    b_hi = t - (t - b)
    b_lo = b - b_hi
    return DoubleDouble(p, ((a_hi * b_hi - p) + a_hi * b_lo + a_lo * b_hi) + a_lo * b_lo)
