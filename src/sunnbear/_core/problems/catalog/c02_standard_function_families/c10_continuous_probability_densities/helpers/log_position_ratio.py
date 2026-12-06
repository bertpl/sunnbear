"""This module holds ``log(y/r)`` for 2 positions ``y`` and ``r`` on a density's axis, with full precision."""

import math

import numba


@numba.njit
def log_position_ratio(y: float, u: float, r: float) -> float:
    """Return ``log(y/r)`` for positive ``y`` and ``r``, with full precision also next to ``y = r``.

    `u` is ``y - r``, which the caller computes with full precision next to the root. Within ``|u| <= r/2`` the
    function returns ``log1p(u/r)``; further out, ``y`` and ``r`` differ by at least a factor 3/2, and
    ``log(y) - log(r)`` loses at most a few bits.
    """
    if abs(u) <= 0.5 * r:
        return math.log1p(u / r)
    else:
        return math.log(y) - math.log(r)
