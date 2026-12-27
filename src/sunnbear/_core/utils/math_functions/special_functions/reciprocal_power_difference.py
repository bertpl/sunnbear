"""This module holds the difference of 2 powers of the same base, ``base^-(r + offset) - base^-r``."""

import math

import numba


@numba.njit
def reciprocal_power_difference(base: float, offset: float, r: float) -> float:
    """Return ``base^-(r + offset) - base^-r`` for ``base > 0``, without cancellation next to ``offset = 0``.

    The difference is ``base^-r*expm1(-offset*ln(base))``, which is proportional to ``offset`` next to 0. Where
    ``base^-offset`` is above e, the 2 powers are subtracted as they are, because ``base^-r`` can then underflow to 0
    while `math.expm1` overflows to infinity, and their product would be NaN. The relative error then grows with
    ``|(r + offset)*ln(base)|``, because the power magnifies the rounding of ``r + offset``.
    """
    exponent = -offset * math.log(base)
    if exponent > 1.0:
        return math.pow(base, -(r + offset)) - math.pow(base, -r)
    else:
        return math.pow(base, -r) * math.expm1(exponent)
