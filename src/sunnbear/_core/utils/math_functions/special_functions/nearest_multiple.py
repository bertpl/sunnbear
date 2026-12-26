"""This module computes the index n of the multiple of a spacing nearest to x, and the offset of x from it."""

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble, dd_add_float, dd_mul_float


@numba.njit
def nearest_multiple_index_and_offset(x: float, spacing: DoubleDouble) -> tuple[float, DoubleDouble]:
    """Return the integer ``n`` with ``n*spacing`` nearest to ``x``, as a float, and the offset ``x - n*spacing``.

    The offset is a double-double, so that a function whose zeros are multiples of ``spacing`` keeps its relative
    accuracy next to a zero. Next to ``x = n*spacing``, the absolute error of the offset is about ``1e-32*x``.

    ``x`` must be finite and below ``2^52*spacing`` in magnitude, so that ``n`` is exact.
    """
    n = math.floor(x / spacing.hi + 0.5) * 1.0
    return n, dd_add_float(dd_mul_float(spacing, -n), x)
