"""This module holds the distance of x from a density formula's root, ``x - c - r``, with full precision."""

import numba


@numba.njit
def distance_from_root(x: float, c: float, r: float) -> float:
    """Return ``u = x - c - r``, the distance of ``x`` from the root ``r + c``, with full precision next to the root.

    ``r + c`` is rarely a float, and ``x - c`` rounds to the spacing of the floats near ``r``, which is coarser than
    that near ``x`` where ``|r + c| < |r|``: either rounding would make ``u`` exactly 0 on several floats around the
    root. The function splits ``r + c`` into its rounded sum ``s`` and the sum's rounding error ``e`` (Knuth's 2-sum,
    exact), and returns ``(x - s) - e``, whose subtraction ``x - s`` is exact next to the root.
    """
    s = r + c
    c_part = s - r
    e = (r - (s - c_part)) + (c - c_part)
    return (x - s) - e
