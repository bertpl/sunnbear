"""This module computes the index n of the multiple n*spacing nearest to x, and the offset x - n*spacing."""

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble, dd_add_float, dd_mul_float


@numba.njit
def nearest_multiple_index_and_offset(x: float, spacing: DoubleDouble) -> tuple[float, DoubleDouble]:
    """Return the integer ``n`` with ``n*spacing`` nearest to ``x``, as a float, and the offset ``x - n*spacing``.

    The offset is computed in double-double arithmetic, so that a function whose zeros are multiples of ``spacing``
    keeps its relative accuracy next to a zero. Next to ``x = n*spacing``, the absolute error of the offset is about
    ``1e-32*x``.

    ``x`` must be finite and below ``2^52*spacing`` in magnitude. For an ``x`` close to the midpoint between 2
    multiples, the rounding of ``x/spacing`` can make ``n`` the index of the other multiple; the offset always belongs
    to the returned ``n``.
    """
    n = math.floor(x / spacing.hi + 0.5) * 1.0
    return n, dd_add_float(dd_mul_float(spacing, -n), x)
