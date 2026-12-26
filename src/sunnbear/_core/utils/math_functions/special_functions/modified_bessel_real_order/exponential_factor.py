"""This module holds the product of a double-double and an exponential, rounded to a float64."""

import numba

from sunnbear._core.utils.double_double import DoubleDouble, dd_exp, dd_mul


@numba.njit
def times_exponential(value: DoubleDouble, exponent: float) -> float:
    """Return ``value*exp(exponent)`` as a float64, for ``|exponent| <= 1000``.

    ``exp(exponent)`` can overflow or underflow where the product does not, so the function multiplies by
    ``exp(exponent/2)`` twice, and the result is infinite only where the product itself overflows.
    """
    exp_of_half_exponent = dd_exp(DoubleDouble(0.5 * exponent, 0.0))
    product = dd_mul(value, exp_of_half_exponent)
    # the 2nd product is a float64 product, because the `lo` part of a double-double is NaN where its `hi` part
    # overflows; `correction` holds the `lo` parts of both factors
    correction = product.lo + product.hi * (exp_of_half_exponent.lo / exp_of_half_exponent.hi)
    return (product.hi + correction) * exp_of_half_exponent.hi
