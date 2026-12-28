"""This module computes in mpmath, for tests, the position ``u`` of a shifted or stretched ``x``."""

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


def mpmath_position_shifted_or_stretched_about_upper_bound(x: float, c: float, r: float, b: float) -> mpmath.mpf:
    """Return the position ``u`` of ``x``, shifted for ``c >= 0`` and stretched about ``b`` for ``c < 0``, at mpmath's
    current precision.

    ``r`` is the root at ``c = 0``, and ``b`` is the upper bound of the interval.
    """
    # measured from b to the left, the function's axis is a half-line that starts at 0
    b = mpmath.mpf(b)
    return b - mpmath_shifted_or_stretched_position(b - x, -c, b - r, math.inf)
