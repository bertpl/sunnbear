"""This module holds the signed offset of x from a formula's root, ``x - c - r``, with full precision.

It also holds the presentation note that explains how the offset is computed.
"""

import numba

from sunnbear._core.utils.double_double import two_sum


@numba.njit
def offset_from_root(x: float, c: float, r: float) -> float:
    """Return ``u = x - c - r``, the signed offset of ``x`` from the root ``r + c``, with full precision next to it.

    Neither direct order keeps that precision: ``x - (r + c)`` rounds the sum ``r + c``, which is rarely a float, and
    ``(x - c) - r`` rounds ``x - c`` to the spacing of the floats near ``r``, which is coarser than the spacing near
    ``x`` where ``|r + c| < |r|``; either rounding makes ``u`` exactly 0 on several floats around the root.

    The function takes ``r + c`` as its rounded sum and the exact rounding error of that sum, and subtracts them from
    ``x`` one after the other; next to the root, the first subtraction is exact.
    """
    root = two_sum(r, c)
    return (x - root.hi) - root.lo


def offset_from_root_note(root_latex: str) -> str:
    """Return the presentation note on how `offset_from_root` computes ``u``, with `root_latex` the root's symbol."""
    return (
        rf"$\tmp{{u}}$ is computed from the exact sum of ${root_latex}$ and $\c$, split into its rounded value and its "
        r"rounding error, so that it is not 0 on several floats of $\x$ around the root."
    )
