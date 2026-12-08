"""This module holds the check of a parameter tuple of a formula of a density or a CDF."""

import math
from collections.abc import Callable

# A tuple's p(r) must be at least 2^-1000, a round value 22 binades above the smallest normal float64. p(r) is a density
# formula's level, its unnormalized density at the root, or a CDF formula's slope at the root; next to the root, f is
# p(r) times a small factor, so the bound keeps f nonzero on both sides of the root.
LOWEST_LOG_DENSITY_AT_ROOT = -1000.0 * math.log(2.0)


def is_distribution_param_tuple_valid(
    compiled_formula: Callable[..., float],
    param_values: tuple[float, ...],
    *,
    interval: tuple[float, float],
    log_density_at_root: float,
    support: tuple[float, float] = (-math.inf, math.inf),
    has_pole_at_lower_end: bool = False,
    has_pole_at_upper_end: bool = False,
) -> bool:
    """Return whether a tuple of a density or a CDF formula meets the conditions of its presentation.

    The conditions are those of `DENSITY_PARAM_CONDITIONS` for a density formula, and of `CDF_PARAM_CONDITIONS` for a
    CDF formula. For a distribution whose support has an end, the function also checks the conditions of
    `SUPPORT_END_PARAM_CONDITIONS`.

    Args:
        compiled_formula: The formula's compiled ``f(x, c, *param_values)``.
        param_values: The tuple, which ends with ``r``, ``d1`` and ``d2``.
        interval: The tuple's interval ``(a, b)``.
        log_density_at_root: ``log p(r)`` for the tuple: for a density formula, the log of its level, the unnormalized
            density at the root; for a CDF formula, the log of the normalized density, the CDF's slope at the root.
        support: The distribution's support ``(lower end, upper end)``; a tuple whose interval reaches outside it is
            invalid. The default is the whole line.
        has_pole_at_lower_end: Whether the density has a pole at the support's lower end, where no bound of a density
            formula may lie. A CDF formula passes False: its CDF is finite at a pole of the density.
        has_pole_at_upper_end: The same at the support's upper end.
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
