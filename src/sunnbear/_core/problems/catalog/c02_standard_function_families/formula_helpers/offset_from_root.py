"""This module holds the signed offset of x from a formula's root, ``x - c - r``, with full precision.

It also holds the presentation note that explains how the offset is computed.
"""

import numba


@numba.njit
def offset_from_root(x: float, c: float, r: float) -> float:
    """Return ``u = x - c - r``, the signed offset of ``x`` from the root ``r + c``, with full precision next to it.

    Neither direct order keeps that precision: ``x - (r + c)`` rounds the sum ``r + c``, which is rarely a float, and
    ``(x - c) - r`` rounds ``x - c`` to the spacing of the floats near ``r``, which is coarser than the spacing near
    ``x`` where ``|r + c| < |r|``; either rounding makes ``u`` exactly 0 on several floats around the root.

    The function splits ``r + c`` into its rounded sum ``s`` and the sum's rounding error ``e``
    (Knuth's 2-sum, exact), and returns ``(x - s) - e``, whose subtraction ``x - s`` is exact next to the root.
    """
    s = r + c
    c_part = s - r
    e = (r - (s - c_part)) + (c - c_part)
    return (x - s) - e


def offset_from_root_note(root_latex: str) -> str:
    """Return the presentation note on how `offset_from_root` computes ``u``, with `root_latex` the root's symbol."""
    return (
        rf"$\tmp{{u}}$ is computed from the exact sum of ${root_latex}$ and $\c$, split into its rounded value and its "
        r"rounding error, so that it is not 0 on several floats of $\x$ around the root."
    )
