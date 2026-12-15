"""This module holds the signed offset of x from a formula's root, ``x - c - r``, with full precision."""

import numba

from sunnbear._core.utils.double_double import two_sum


@numba.njit
def offset_from_root(x: float, c: float, r: float) -> float:
    """Return ``u = x - c - r``, the signed offset of ``x`` from the root ``r + c``, with full precision next to it.

    Neither direct order keeps that precision: ``x - (r + c)`` rounds the sum ``r + c``, which is rarely a float, and
    ``(x - c) - r`` rounds ``x - c`` to the spacing of the floats near ``r``, which is coarser than the spacing near
    ``x`` where ``|r + c| < |r|``; either rounding makes ``u`` exactly 0 on several floats around the root.

    ``c`` is the amount by which the formula shifts x: its parameter ``c``, or a multiple of it.

    The function takes ``r + c`` as its rounded sum and the exact rounding error of that sum, and subtracts them from
    ``x`` one after the other; next to the root, the first subtraction is exact.
    """
    root = two_sum(r, c)
    return (x - root.hi) - root.lo
