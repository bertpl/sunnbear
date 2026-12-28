"""This module computes in mpmath, for tests, the position ``u`` of `shifted_or_stretched_position_and_offsets`."""

import math

import mpmath


def mpmath_shifted_or_stretched_position(x: float, c: float, r: float, upper_end: float) -> mpmath.mpf:
    """Return the position ``u`` of ``x`` on the function's own axis, at mpmath's current precision.

    ``x`` is stretched about 0 for ``c > 0`` and about a finite upper end for ``c < 0``, and shifted otherwise.

    Args:
        x: The x-value.
        c: The value of ``c``.
        r: The root's location on the function's axis at ``c = 0``.
        upper_end: The upper end of the function's domain, or ``math.inf`` for a half-line.
    """
    x, c, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
    if c > 0:
        return x * r / (r + c)
    elif c < 0 and upper_end < math.inf:
        return upper_end - (upper_end - x) * (upper_end - r) / (upper_end - r - c)
    else:
        return x - c


def mpmath_distance_from_pole_at_1(x: float, c: float, d: float) -> mpmath.mpf:
    """Return ``u - 1`` for a zeta function's formula, with ``u`` the shifted or stretched ``x``, at mpmath's precision.

    ``d`` is the signed distance from the pole at 1 to the root at ``c = 0``. The function's domain ends at the pole.
    Left of the pole, the domain runs from the pole to the left, so ``x - 1``, ``c`` and ``d`` are mirrored.
    """
    side = math.copysign(1.0, d)
    return side * mpmath_shifted_or_stretched_position(side * (mpmath.mpf(x) - 1), side * c, side * d, math.inf)
