"""This module holds the cosine and the sine of a double-double angle, as float64 values."""

import math

import numba

from .arithmetic import dd_mul_float, dd_sub
from .double_double import DD_TWO_PI, DoubleDouble


@numba.njit
def cosine_and_sine_of_double_double(angle: DoubleDouble) -> tuple[float, float]:
    """Return the cosine and the sine of `angle`, in this order, each with an absolute error of about 1e-16.

    The error stays that small for an angle up to about 1e15. Where the cosine or the sine is close to 0, the error of
    that cosine or sine is smaller: about 1e-16 times the magnitude of the result, plus about 1e-32 times the angle.
    """
    # subtract the multiple of 2*pi nearest to the angle, as a double-double
    n_turns = math.floor(angle.hi / DD_TWO_PI.hi + 0.5)
    rest = dd_sub(angle, dd_mul_float(DD_TWO_PI, float(n_turns)))
    cosine = math.cos(rest.hi)
    sine = math.sin(rest.hi)
    # apply the lo part of the remaining angle as a 1st-order correction
    return cosine - sine * rest.lo, sine + cosine * rest.lo
