"""This module holds the Dirichlet kernel and the Fejér kernel, each minus a level.

- The Dirichlet kernel is ``D_n(x) = sin(n*x/2)/(n*sin(x/2))``, for an odd ``n``. It has the period ``2*pi``, with a
  peak of height 1 at each multiple of ``2*pi``, and its zeros are the other multiples of ``2*pi/n``.
- The Fejér kernel is ``D_n(x)^2``, for every ``n``. It has the same peaks and the same zeros, but it is never negative,
  so it touches 0 at each zero without crossing it.

The offset of ``x`` from the nearest peak is computed as a double-double, and the kernel is computed from that offset,
also as a double-double. So the kernel keeps its accuracy next to every peak, where both sines are close to 0, and next
to every zero.

The level is subtracted before the result is rounded to float64, so the difference also keeps its accuracy where the
kernel crosses the level.

Source: the definition of the sine, DLMF 4.14 (NIST Digital Library of Mathematical Functions,
https://dlmf.nist.gov/4.14), and the double-double arithmetic of `sunnbear._core.utils.double_double`.
"""

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_div,
    dd_div_float,
    dd_mul,
    dd_mul_float,
    dd_sin_pi,
    dd_sub_float,
)

from .nearest_multiple import nearest_multiple_index_and_offset

_DD_TWO_PI = DoubleDouble(2.0 * DD_PI.hi, 2.0 * DD_PI.lo)
# The Dirichlet kernel differs from 1 by about ``(n*offset)^2/24`` at a small offset from a peak. For offsets below this
# constant, products of the double-double arithmetic can underflow, so the function takes the kernel as 1. The error of
# that value is far below the precision of a double-double.
_LOWEST_ABS_OFFSET_OF_QUOTIENT_FORM = 1e-150


@numba.njit
def dirichlet_kernel_minus_level(x: float, n: float, level: float) -> float:
    """Return ``D_n(x) - level``, with ``D_n(x) = sin(n*x/2)/(n*sin(x/2))``, for an odd integer ``n``.

    The absolute error is at most 1 ulp of the result plus about ``1e-31*(1 + n*|x|)``. The result therefore loses
    relative accuracy only at an ``x`` so close to a root that the result is not much larger than
    ``1e-31*(1 + n*|x|)``.

    The error bound is verified for ``n`` up to 2^24 and ``|x|`` up to 2^28.

    The function does not check ``n``. For an even ``n``, the result has the wrong sign next to every 2nd multiple of
    ``2*pi``, because the kernel is -1 there, not 1.
    """
    return dd_sub_float(_dd_dirichlet_kernel(x, n), level).hi


@numba.njit
def fejer_kernel_minus_level(x: float, n: float, level: float) -> float:
    """Return ``D_n(x)^2 - level``, with ``D_n(x) = sin(n*x/2)/(n*sin(x/2))``, for an integer ``n`` above 0.

    The absolute error is at most 1 ulp of the result plus about ``1e-31*(1 + n*|x|)``, verified for ``n`` up to 2^24
    and ``|x|`` up to 2^28.

    Unlike `dirichlet_kernel_minus_level`, this function also holds for an even ``n``, because the square removes the
    minus sign that ``D_n`` then has next to every 2nd multiple of ``2*pi``.
    """
    dirichlet_kernel = _dd_dirichlet_kernel(x, n)
    return dd_sub_float(dd_mul(dirichlet_kernel, dirichlet_kernel), level).hi


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _dd_dirichlet_kernel(x: float, n: float) -> DoubleDouble:
    """Return ``D_n(x)`` as a double-double, from the offset of ``x`` from the nearest peak.

    For an even ``n``, the result has the wrong sign next to every 2nd multiple of ``2*pi``.
    """
    _, offset_from_peak = nearest_multiple_index_and_offset(x, _DD_TWO_PI)
    if abs(offset_from_peak.hi) < _LOWEST_ABS_OFFSET_OF_QUOTIENT_FORM:
        return DoubleDouble(1.0, 0.0)
    else:
        offset_in_periods = dd_div(offset_from_peak, _DD_TWO_PI)
        ratio_of_sines = dd_div(dd_sin_pi(dd_mul_float(offset_in_periods, n)), dd_sin_pi(offset_in_periods))
        return dd_div_float(ratio_of_sines, n)
