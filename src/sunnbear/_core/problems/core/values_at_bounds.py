"""This module holds the lower limit on the size of a formula's values at the bounds of the interval."""

from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS

from .types import XCFun


def has_large_enough_abs_values_at_bounds(xc_fun: XCFun, a: float, b: float) -> bool:
    """Return whether ``abs(f)`` is at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS` at both bounds, at ``c = 0``.

    On a tail that falls toward a bound, ``abs(f)`` is smallest at that bound. So this check finds a tail on which ``f``
    underflows, or nearly does, without a search inside the interval.

    The result is False if ``f`` is NaN at a bound.
    """
    abs_value_at_a, abs_value_at_b = abs(xc_fun(a, 0.0)), abs(xc_fun(b, 0.0))
    return abs_value_at_a >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS and abs_value_at_b >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS
