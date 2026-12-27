"""This module holds the normalized sinc function ``sin(pi*x)/(pi*x)``, and the difference of 2 of its values.

Both compute ``sinc`` as a double-double, dividing ``sin(pi*x)`` by ``pi*x``; `dd_sin_pi` computes ``sin(pi*x)`` and
reduces ``x`` modulo 1 without rounding. So ``sinc`` keeps its relative accuracy next to each of its zeros at the
nonzero integers, and the difference keeps its relative accuracy where the 2 values of ``sinc`` nearly cancel, as next
to the flat maximum at 0.

Source: the sine's definition, DLMF 4.14 (NIST Digital Library of Mathematical Functions,
https://dlmf.nist.gov/4.14), and the double-double arithmetic of `sunnbear._core.utils.double_double`.
"""

import math

import numba

from sunnbear._core.utils.double_double import DD_PI, DoubleDouble, dd_div, dd_mul, dd_sin_pi, dd_sub, two_sum

# Every float64 at or above 2^52 in magnitude is an integer, where sinc is 0.
_TWO_POW_52 = 2.0**52


@numba.njit
def sinc(x: float) -> float:
    """Return the normalized sinc function ``sin(pi*x)/(pi*x)``, within 1 ulp: 1 at 0, 0 at infinity, NaN for NaN."""
    if math.isnan(x):
        return x
    else:
        return _sinc_double_double(DoubleDouble(x, 0.0)).hi


@numba.njit
def sinc_difference(offset: float, r: float) -> float:
    """Return ``sinc(r + offset) - sinc(r)`` with full precision, also next to ``offset = 0``.

    The sum ``r + offset`` is exact as a double-double, and the 2 values of ``sinc`` are subtracted as double-doubles,
    whose relative error is a few times 2^-106.

    So the difference keeps its relative accuracy as long as it is above about 1e-30 of ``sinc(r)``, also next to the
    flat maximum at 0, where the 2 values of ``sinc`` differ by about ``pi^2*r*offset/3``.

    The result is NaN where ``r`` or ``r + offset`` is NaN or infinite.
    """
    return dd_sub(_sinc_double_double(two_sum(r, offset)), _sinc_double_double(DoubleDouble(r, 0.0))).hi


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _sinc_double_double(x: DoubleDouble) -> DoubleDouble:
    """Return ``sinc(x)`` as a double-double, with a relative error of a few times 2^-106, for an `x` that is not NaN.

    It returns the limit 1 at 0, 0 at infinity, and 0 at every float64 of at least 2^52 in magnitude, because every
    such float64 is an integer.
    """
    if x.hi == 0.0:
        return DoubleDouble(1.0, 0.0)
    elif x.lo == 0.0 and abs(x.hi) >= _TWO_POW_52:
        return DoubleDouble(0.0, 0.0)
    else:
        return dd_div(dd_sin_pi(x), dd_mul(DD_PI, x))
