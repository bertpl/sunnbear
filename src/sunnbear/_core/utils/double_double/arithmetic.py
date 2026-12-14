"""This module holds the sum, difference, product and quotient of double-doubles.

Each operation takes 2 normalized double-doubles and returns a normalized double-double; its form with the suffix
`_float` takes a float64 as its second operand. A `_float` form returns exactly what the full form returns for
``DoubleDouble(b, 0.0)``, with the terms that vanish for ``lo = 0`` left out.

The relative error of each result is at most a few times 2^-106, also where a sum or a difference cancels, as long as
the result stays above about 2^-969 in magnitude; below that, its ``lo`` part loses digits.

The sums and products are algorithms that M. Joldes, J.-M. Muller and V. Popescu analyze in "Tight and rigorous error
bounds for basic building blocks of double-word arithmetic", ACM Trans. Math. Softw. 44(2), article 15res (2017),
doi:10.1145/3121432; the quotients are long division. All of them are built on the error-free transformations of
`error_free_transformations`.

The operations assume finite operands and a finite result: where a result overflows, its parts are infinite or NaN.
"""

import numba

from .double_double import DoubleDouble
from .error_free_transformations import fast_two_sum, two_product, two_sum


@numba.njit
def dd_add(a: DoubleDouble, b: DoubleDouble) -> DoubleDouble:
    """Return ``a + b``.

    The ``hi`` parts and the ``lo`` parts are each added with `two_sum`, so that a cancellation of the ``hi`` parts
    leaves the ``lo`` parts' sum exact.
    """
    s = two_sum(a.hi, b.hi)
    t = two_sum(a.lo, b.lo)
    v = fast_two_sum(s.hi, s.lo + t.hi)
    return fast_two_sum(v.hi, v.lo + t.lo)


@numba.njit
def dd_add_float(a: DoubleDouble, b: float) -> DoubleDouble:
    """Return ``a + b`` for a float64 `b`."""
    s = two_sum(a.hi, b)
    return fast_two_sum(s.hi, s.lo + a.lo)


@numba.njit
def dd_sub(a: DoubleDouble, b: DoubleDouble) -> DoubleDouble:
    """Return ``a - b``."""
    return dd_add(a, DoubleDouble(-b.hi, -b.lo))


@numba.njit
def dd_sub_float(a: DoubleDouble, b: float) -> DoubleDouble:
    """Return ``a - b`` for a float64 `b`."""
    return dd_add_float(a, -b)


@numba.njit
def dd_mul(a: DoubleDouble, b: DoubleDouble) -> DoubleDouble:
    """Return ``a*b``.

    The product of the ``hi`` parts is exact through `two_product`, and the cross terms ``a.hi*b.lo + a.lo*b.hi`` are
    added to its error; the term ``a.lo*b.lo``, below 2^-106 of the product, is left out.
    """
    p = two_product(a.hi, b.hi)
    return fast_two_sum(p.hi, p.lo + (a.hi * b.lo + a.lo * b.hi))


@numba.njit
def dd_mul_float(a: DoubleDouble, b: float) -> DoubleDouble:
    """Return ``a*b`` for a float64 `b`."""
    p = two_product(a.hi, b)
    return fast_two_sum(p.hi, p.lo + a.lo * b)


@numba.njit
def dd_div(a: DoubleDouble, b: DoubleDouble) -> DoubleDouble:
    """Return ``a/b`` for a nonzero `b`.

    This is long division: the quotient ``q1`` of the ``hi`` parts leaves the remainder ``a - q1*b``, computed as a
    double-double, whose quotient by ``b.hi`` is the correction ``q2``. A `b` of 0 raises `ZeroDivisionError`.
    """
    q1 = a.hi / b.hi
    r = dd_sub(a, dd_mul_float(b, q1))
    return fast_two_sum(q1, r.hi / b.hi)


@numba.njit
def dd_div_float(a: DoubleDouble, b: float) -> DoubleDouble:
    """Return ``a/b`` for a nonzero float64 `b`; a `b` of 0 raises `ZeroDivisionError`."""
    q1 = a.hi / b
    r = dd_sub(a, two_product(b, q1))
    return fast_two_sum(q1, r.hi / b)
