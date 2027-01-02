"""This module holds the check of a parameter tuple of a formula of a density or a CDF."""

import math
from collections.abc import Callable

from sunnbear._core.problems.core import ParamTupleValidity
from sunnbear._core.problems.core.values_at_bounds import has_large_enough_abs_values_at_bounds
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS

from .param_conditions import (
    CDFParamConditions,
    CDFSupportEndParamConditions,
    DensityParamConditions,
    DensityPoleParamConditions,
    DensityRootAwayFromOriginParamConditions,
    DensitySupportEndParamConditions,
    PeriodicDensityParamConditions,
)

# For a density formula, p(r) is the level, the constant that the formula subtracts: the unnormalized density at the
# root. For a CDF formula, p(r) is the CDF's slope at the root.
#
# A tuple's p(r) must be at least `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`. Next to the root, f is p(r) times a small factor,
# so this limit keeps f nonzero on both sides of the root.
LOWEST_LOG_DENSITY_AT_ROOT = math.log(LOWEST_ABS_VALUE_AWAY_FROM_ROOTS)

# For a root closer to 0 than this limit, candidate validation finds no usable range of ``c``: the bound toward 0 then
# lies so close to the root that a tiny ``c`` moves the root out of the interval.
LOWEST_ABS_ROOT_NEAR_ORIGIN = 1e-6


def check_distribution_param_tuple_validity(  # noqa: C901 — each branch is 1 condition, in the order of the checks
    compiled_formula: Callable[..., float],
    param_values: tuple[float, ...],
    *,
    interval: tuple[float, float],
    log_density_at_root: float,
    is_cdf: bool = False,
    is_periodic: bool = False,
    needs_root_away_from_origin: bool = False,
    support: tuple[float, float] = (-math.inf, math.inf),
    has_pole_at_lower_end: bool = False,
    has_pole_at_upper_end: bool = False,
) -> ParamTupleValidity:
    """Check the conditions that the density formulas share, or those that the CDF formulas share.

    The conditions are those of:

    - `DensityParamConditions` or `CDFParamConditions`, for every formula;
    - `PeriodicDensityParamConditions`, for a density of a periodic distribution;
    - `DensityRootAwayFromOriginParamConditions`, for a density whose root can lie close to 0;
    - `DensitySupportEndParamConditions` or `CDFSupportEndParamConditions`, for a support with an end;
    - `DensityPoleParamConditions`, for a density that can have a pole at a support end.

    Args:
        compiled_formula: The formula's compiled ``f(x, c, *param_values)``.
        param_values: The tuple, which ends with ``r``, ``d1`` and ``d2``.
        interval: The tuple's interval ``(a, b)``.
        log_density_at_root: The log of the density at the root:

            - for a density formula, ``log p(r)``, where ``p(r)`` is the formula's level: the unnormalized density at
              the root;
            - for a CDF formula, ``log F'(r)``, where ``F'(r)`` is the CDF's slope at the root: the normalized density.
        is_cdf: Whether the formula is a CDF formula. Such a formula leaves `has_pole_at_lower_end` and
            `has_pole_at_upper_end` False, because the CDF is finite at a pole of the density.
        is_periodic: Whether the formula is a density of a periodic distribution. Its mode must then lie at 0, and its
            period must be ``2*pi``.
        needs_root_away_from_origin: Whether ``|r|`` must be at least `LOWEST_ABS_ROOT_NEAR_ORIGIN`, for a density
            whose recipes put the root close to 0.
        support: The distribution's support ``(lower end, upper end)``.
        has_pole_at_lower_end: Whether the density has a pole at the support's lower end.
        has_pole_at_upper_end: The same at the support's upper end.
    """
    if is_cdf:
        conditions = CDFParamConditions
        support_end_conditions = CDFSupportEndParamConditions
    else:
        conditions = DensityParamConditions
        support_end_conditions = DensitySupportEndParamConditions

    r, d1, d2 = param_values[-3:]
    a, b = interval
    is_bound_on_pole = (has_pole_at_lower_end and a == support[0]) or (has_pole_at_upper_end and b == support[1])
    if not (d1 > 0.0 and d2 > 0.0):
        return ParamTupleValidity.new_invalid(conditions.DISTANCES_ARE_POSITIVE)
    elif is_periodic and not 0.0 < r < math.pi:
        return ParamTupleValidity.new_invalid(PeriodicDensityParamConditions.ROOT_LIES_ON_FALLING_FLANK)
    elif is_periodic and not (d1 + d2) * r < math.tau:
        return ParamTupleValidity.new_invalid(PeriodicDensityParamConditions.INTERVAL_IS_SHORTER_THAN_PERIOD)
    elif needs_root_away_from_origin and not abs(r) >= LOWEST_ABS_ROOT_NEAR_ORIGIN:
        return ParamTupleValidity.new_invalid(DensityRootAwayFromOriginParamConditions.ROOT_IS_AWAY_FROM_ORIGIN)
    elif not (support[0] <= a and b <= support[1]):
        return ParamTupleValidity.new_invalid(support_end_conditions.INTERVAL_LIES_INSIDE_SUPPORT)
    elif is_bound_on_pole:
        return ParamTupleValidity.new_invalid(DensityPoleParamConditions.NO_BOUND_LIES_ON_POLE)
    elif not log_density_at_root >= LOWEST_LOG_DENSITY_AT_ROOT:
        return ParamTupleValidity.new_invalid(conditions.DENSITY_AT_ROOT_IS_LARGE_ENOUGH)
    elif not _has_opposite_signs_at_bounds(compiled_formula, param_values, interval):
        return ParamTupleValidity.new_invalid(conditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
    elif not has_large_enough_abs_values_at_bounds(lambda x, c: compiled_formula(x, c, *param_values), a, b):
        return ParamTupleValidity.new_invalid(conditions.FUNCTION_IS_NONZERO_AT_BOUNDS)
    else:
        return ParamTupleValidity.new_valid()


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _has_opposite_signs_at_bounds(
    compiled_formula: Callable[..., float], param_values: tuple[float, ...], interval: tuple[float, float]
) -> bool:
    """Return whether ``f`` is negative at one bound of the interval and positive at the other, at ``c = 0``.

    The function evaluates the compiled formula. `Formula._has_opposite_signs_at_bounds` evaluates plain Python, which
    takes about 100 times as long for these formulas.
    """
    a, b = interval
    value_at_a = compiled_formula(a, 0.0, *param_values)
    value_at_b = compiled_formula(b, 0.0, *param_values)
    return value_at_a < 0.0 < value_at_b or value_at_b < 0.0 < value_at_a
