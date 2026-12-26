"""This module holds the product of a double-double and an exponential, rounded to a float64."""

import numba

from sunnbear._core.utils.double_double import DoubleDouble, dd_exp, dd_mul


@numba.njit
def times_exponential(value: DoubleDouble, y: float) -> float:
    """Return ``value*exp(y)`` as a float64, for ``|y| <= 1000``, infinite only where the product itself overflows.

    ``exp(y)`` can overflow or underflow where the product does not, so the function multiplies by ``exp(y/2)`` twice.

    The 2nd product is a float64 product, because the ``lo`` part of a double-double is NaN where its ``hi`` part
    overflows. The ``lo`` parts correct its 1st factor.
    """
    half_factor = dd_exp(DoubleDouble(0.5 * y, 0.0))
    product = dd_mul(value, half_factor)
    correction = product.lo + product.hi * (half_factor.lo / half_factor.hi)
    return (product.hi + correction) * half_factor.hi
