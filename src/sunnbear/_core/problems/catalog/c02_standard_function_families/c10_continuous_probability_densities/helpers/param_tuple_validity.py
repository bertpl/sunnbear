"""This module holds the check of a density formula's parameter tuple."""

import math
from collections.abc import Callable

# A tuple's level p(r) must be at least 2^-1000: a round value 22 binades above the smallest normal float64, so that f,
# the level times a small factor next to the root, stays nonzero on both sides of the root.
LOWEST_LOG_LEVEL = -1000.0 * math.log(2.0)


def is_density_param_tuple_valid(
    compiled_formula: Callable[..., float],
    param_values: tuple[float, ...],
    *,
    interval: tuple[float, float],
    log_level: float,
) -> bool:
    """Return whether a density formula's tuple meets the conditions of `DENSITY_PARAM_CONDITIONS`.

    The tuple is valid when its distances ``d1`` and ``d2`` are positive, its level ``p(r)`` is at least ``2^-1000``,
    and, at ``c = 0``, ``f`` has opposite nonzero signs at the 2 bounds, which leaves out a 2nd root at the same level.

    Args:
        compiled_formula: The formula's compiled ``f(x, c, *param_values)``.
        param_values: The tuple, which ends with ``r``, ``d1`` and ``d2``.
        interval: The tuple's interval ``(a, b)``.
        log_level: ``log p(r)`` for the tuple.
    """
    d1, d2 = param_values[-2:]
    if not (d1 > 0.0 and d2 > 0.0 and log_level >= LOWEST_LOG_LEVEL):
        return False
    else:
        a, b = interval
        value_at_a = compiled_formula(a, 0.0, *param_values)
        value_at_b = compiled_formula(b, 0.0, *param_values)
        return value_at_a < 0.0 < value_at_b or value_at_b < 0.0 < value_at_a
