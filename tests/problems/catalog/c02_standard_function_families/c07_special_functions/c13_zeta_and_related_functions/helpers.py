"""This module holds the shared mpmath reference of the tests of the zeta functions' formulas."""

import math

import mpmath

from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


def mpmath_shifted_or_stretched_argument(x: float, c: float, d: float) -> mpmath.mpf:
    """Return the argument ``u`` of a zeta function's formula, the shifted or stretched ``x``, at mpmath's precision.

    ``d`` is the signed distance from the pole at 1 to the root at ``c = 0``.
    """
    # the function's domain ends at the pole; `mpmath_shifted_or_stretched_position` expects a domain that runs from 0
    # to the right, so left of the pole, the signs of x - 1, c, d and the result are flipped
    side = math.copysign(1.0, d)
    return 1 + side * mpmath_shifted_or_stretched_position(side * (mpmath.mpf(x) - 1), side * c, side * d, math.inf)
