"""This module holds what the formulas of the zeta functions share.

It holds the lowest valid distances of a root and of an interval bound from the pole at 1, and an upper bound of the
absolute function value on the waves left of 0.
"""

import math

from sunnbear._core.utils.math_functions import gamma_function

# At this distance of the root from the pole, a bound between them still leaves a wide enough range of ``c``.
LOWEST_DISTANCE_OF_ROOT_FROM_POLE = 2.0**-20
# For a bound closer to the pole than this, the range of ``c`` is too narrow for a valid test problem.
LOWEST_DISTANCE_OF_BOUND_FROM_POLE = 2.0**-30


def highest_possible_abs_value_on_waves(lower: float, *, power_base: float) -> float:
    """Return an upper bound of ``|zeta(x - c)|`` or ``|eta(x - c)|`` on the waves left of 0.

    The result is an upper bound only where the function nears `HIGHEST_ABS_FUNCTION_VALUE` in size. Next to ``x = 0``,
    a wave can be higher than the result, but there both are far below that limit.

    Args:
        lower: The lower bound of the interval.
        power_base: The base ``B`` of the factor ``B^(x - 1)`` in the upper bound: ``2*pi`` for ``zeta``, and ``pi`` for
            ``eta``.
    """
    # The c-range ends at the latest where a root of f reaches the lower bound. Where f nears
    # `HIGHEST_ABS_FUNCTION_VALUE`, the roots of f lie at the even integers or right next to them, so ``x - c`` stays
    # right of the even integer at or left of `lower`.
    even_integer_at_or_below_lower = 2.0 * math.floor(0.5 * min(lower, 0.0))
    # The reflection formula gives ``|zeta(x)|`` as ``2*(2*pi)^(x - 1)*|sin(pi*x/2)|*Gamma(1 - x)*zeta(1 - x)``.
    # ``|eta(x)|`` is ``(2^(1 - x) - 1)*|zeta(x)|``, and ``(2^(1 - x) - 1)*(2*pi)^(x - 1)`` is below ``pi^(x - 1)``.
    #
    # Where the function nears `HIGHEST_ABS_FUNCTION_VALUE`, ``power_base^(x - 1)*Gamma(1 - x)`` grows as x decreases,
    # and ``2*zeta(1 - x)`` is below 2.1.
    return (
        2.1
        * power_base ** (even_integer_at_or_below_lower - 1.0)
        * gamma_function(1.0 - even_integer_at_or_below_lower)
    )
