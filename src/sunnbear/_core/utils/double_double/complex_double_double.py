"""This module holds complex numbers whose real and imaginary parts are double-doubles, their product and reciprocal."""

from typing import NamedTuple

import numba

from .arithmetic import dd_add, dd_div, dd_mul, dd_sub
from .double_double import DoubleDouble


class ComplexDoubleDouble(NamedTuple):
    """A `ComplexDoubleDouble` is a complex number whose real and imaginary parts are double-doubles."""

    re: DoubleDouble
    im: DoubleDouble


# ==================================================================================================
#  Helpers
# ==================================================================================================
# numba cannot compile a method of `ComplexDoubleDouble`, so its arithmetic consists of module-level functions.
@numba.njit
def cdd_mul(z: ComplexDoubleDouble, w: ComplexDoubleDouble) -> ComplexDoubleDouble:
    """Return the product ``z*w``."""
    return ComplexDoubleDouble(
        dd_sub(dd_mul(z.re, w.re), dd_mul(z.im, w.im)), dd_add(dd_mul(z.re, w.im), dd_mul(z.im, w.re))
    )


@numba.njit
def cdd_reciprocal(z: ComplexDoubleDouble) -> ComplexDoubleDouble:
    """Return ``1/z``."""
    modulus_squared = dd_add(dd_mul(z.re, z.re), dd_mul(z.im, z.im))
    minus_im = DoubleDouble(-z.im.hi, -z.im.lo)
    return ComplexDoubleDouble(dd_div(z.re, modulus_squared), dd_div(minus_im, modulus_squared))
