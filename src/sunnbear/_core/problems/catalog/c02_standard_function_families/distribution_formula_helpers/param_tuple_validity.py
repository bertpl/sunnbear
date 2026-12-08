"""This module holds the check of a density formula's parameter tuple."""

import math
from collections.abc import Callable

# A tuple's level p(r) must be at least 2^-1000: a round value 22 binades above the smallest normal float64, so that f,
# the level times a small factor next to the root, stays nonzero on both sides of the root.
LOWEST_LOG_DENSITY_AT_ROOT = -1000.0 * math.log(2.0)


def is_density_param_tuple_valid(
    compiled_formula: Callable[..., float],
    param_values: tuple[float, ...],
    *,
    interval: tuple[float, float],
    log_density_at_root: float,
    support: tuple[float, float] = (-math.inf, math.inf),
    has_pole_at_lower_end: bool = False,
    has_pole_at_upper_end: bool = False,
) -> bool:
    """Return whether a density formula's tuple meets the conditions of `DENSITY_PARAM_CONDITIONS`.

    For a density whose support has an end, the function also checks the conditions of `SUPPORT_END_PARAM_CONDITIONS`.

    Args:
        compiled_formula: The formula's compiled ``f(x, c, *param_values)``.
        param_values: The tuple, which ends with ``r``, ``d1`` and ``d2``.
        interval: The tuple's interval ``(a, b)``.
        log_density_at_root: ``log p(r)`` for the tuple.
        support: The density's support ``(lower end, upper end)``; a tuple whose interval reaches outside it is
            invalid. The default is the whole line.
        has_pole_at_lower_end: Whether the density has a pole at the support's lower end, where no bound may lie.
        has_pole_at_upper_end: Whether the density has a pole at the support's upper end, where no bound may lie.
    """
    d1, d2 = param_values[-2:]
    a, b = interval
    is_bound_on_pole = (has_pole_at_lower_end and a == support[0]) or (has_pole_at_upper_end and b == support[1])
    has_valid_interval = d1 > 0.0 and d2 > 0.0 and support[0] <= a and b <= support[1] and not is_bound_on_pole
    if not (has_valid_interval and log_density_at_root >= LOWEST_LOG_DENSITY_AT_ROOT):
        return False
    else:
        value_at_a = compiled_formula(a, 0.0, *param_values)
        value_at_b = compiled_formula(b, 0.0, *param_values)
        return value_at_a < 0.0 < value_at_b or value_at_b < 0.0 < value_at_a
