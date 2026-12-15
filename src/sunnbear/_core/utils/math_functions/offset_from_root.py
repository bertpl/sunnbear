"""This module holds the signed offset of x from a formula's root, ``x - shift - r``, with full precision."""

import numba

from sunnbear._core.utils.double_double import two_sum


@numba.njit
def offset_from_root(x: float, shift: float, r: float) -> float:
    """Return ``x - shift - r``, the signed offset of ``x`` from the root ``r + shift``, with full precision near it.

    ``shift`` is the formula's shift of x: its parameter ``c``, or a multiple of it.

    Neither direct order keeps that precision, because each makes the offset exactly 0 on several floats around the
    root:

    - ``x - (r + shift)`` rounds the sum ``r + shift``, which is rarely a float;
    - ``(x - shift) - r`` rounds ``x - shift`` to the spacing of the floats near ``r``, which is coarser than the
      spacing near ``x`` where ``|r + shift| < |r|``.

    The function takes ``r + shift`` as its rounded sum and the exact rounding error of that sum, and subtracts them
    from ``x`` one after the other; next to the root, the first subtraction is exact.
    """
    root = two_sum(r, shift)
    return (x - root.hi) - root.lo
