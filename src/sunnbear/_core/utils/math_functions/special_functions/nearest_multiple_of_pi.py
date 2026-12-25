"""This module holds the split of x into the nearest multiple of pi and the offset from it."""

import math

import numba

from sunnbear._core.utils.double_double import DD_PI, dd_add_float, dd_mul_float


@numba.njit
def nearest_multiple_of_pi_and_offset(x: float) -> tuple[float, float]:
    """Return the integer ``n`` with ``n*pi`` nearest to ``x``, as a float, and the offset ``x - n*pi``.

    The offset is computed in double-double arithmetic, so that a function whose zeros are the multiples of ``pi`` keeps
    its relative accuracy next to a zero. Next to ``x = n*pi``, the absolute error of the offset is about ``1e-32*x``.
    """
    n = math.floor(x / math.pi + 0.5) * 1.0
    return n, dd_add_float(dd_mul_float(DD_PI, -n), x).hi
