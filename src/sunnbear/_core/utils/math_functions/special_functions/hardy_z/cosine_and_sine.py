"""This module holds the cosine and the sine of a double-double angle, as float64 values."""

import math

import numba

from sunnbear._core.utils.double_double import DD_PI, DoubleDouble, dd_mul_float, dd_sub

DD_TWO_PI = DoubleDouble(2.0 * DD_PI.hi, 2.0 * DD_PI.lo)


@numba.njit
def cosine_and_sine(angle: DoubleDouble) -> tuple[float, float]:
    """Return the cosine and the sine of `angle`, each with an absolute error of about 1e-16, also for a large angle.

    The multiple of ``2*pi`` nearest to `angle` is subtracted as a double-double. The ``lo`` part of the remaining angle
    is applied to both functions as a 1st-order correction.
    """
    n_turns = math.floor(angle.hi / DD_TWO_PI.hi + 0.5)
    rest = dd_sub(angle, dd_mul_float(DD_TWO_PI, float(n_turns)))
    cosine = math.cos(rest.hi)
    sine = math.sin(rest.hi)
    return cosine - sine * rest.lo, sine + cosine * rest.lo
