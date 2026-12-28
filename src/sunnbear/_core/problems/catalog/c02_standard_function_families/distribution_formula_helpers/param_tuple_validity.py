"""This module holds the checks of a parameter tuple of a formula of a density or a CDF."""

import math
from collections.abc import Callable

from sunnbear._core.problems.core import ParamTupleValidity

from .param_conditions import (
    CdfParamConditions,
    CdfSupportEndParamConditions,
    DensityParamConditions,
    DensityPoleParamConditions,
    DensitySupportEndParamConditions,
)

# A tuple's p(r) must be at least 2^-1000, a round value 22 binades above the smallest normal float64. p(r) is a density
# formula's level, its unnormalized density at the root, or a CDF formula's slope at the root; next to the root, f is
# p(r) times a small factor, so the bound keeps f nonzero on both sides of the root.
LOWEST_LOG_DENSITY_AT_ROOT = -1000.0 * math.log(2.0)


def check_density_param_tuple_validity(
    compiled_formula: Callable[..., float],
    param_values: tuple[float, ...],
    *,
    interval: tuple[float, float],
    log_density_at_root: float,
    support: tuple[float, float] = (-math.inf, math.inf),
    has_pole_at_lower_end: bool = False,
    has_pole_at_upper_end: bool = False,
) -> ParamTupleValidity:
    """Check the conditions that the density formulas share.

    The conditions are those of `DensityParamConditions`, for a support with an end also those of
    `DensitySupportEndParamConditions`, and for a density that can have a pole there also those of
    `DensityPoleParamConditions`.

    Args:
        compiled_formula: The formula's compiled ``f(x, c, *param_values)``.
        param_values: The tuple, which ends with ``r``, ``d1`` and ``d2``.
        interval: The tuple's interval ``(a, b)``.
        log_density_at_root: ``log p(r)`` for the tuple, the log of the formula's level, the unnormalized density at the
            root.
        support: The distribution's support ``(lower end, upper end)``. The default is the whole line.
        has_pole_at_lower_end: Whether the density has a pole at the support's lower end.
        has_pole_at_upper_end: The same at the support's upper end.
    """
    d1, d2 = param_values[-2:]
    a, b = interval
    is_bound_on_pole = (has_pole_at_lower_end and a == support[0]) or (has_pole_at_upper_end and b == support[1])
    if not (d1 > 0.0 and d2 > 0.0):
        return ParamTupleValidity.invalid(DensityParamConditions.DISTANCES_ARE_POSITIVE)
    elif not (support[0] <= a and b <= support[1]):
        return ParamTupleValidity.invalid(DensitySupportEndParamConditions.INTERVAL_LIES_INSIDE_SUPPORT)
    elif is_bound_on_pole:
        return ParamTupleValidity.invalid(DensityPoleParamConditions.NO_BOUND_LIES_ON_POLE)
    elif not log_density_at_root >= LOWEST_LOG_DENSITY_AT_ROOT:
        return ParamTupleValidity.invalid(DensityParamConditions.DENSITY_AT_ROOT_IS_LARGE_ENOUGH)
    elif not _has_opposite_signs_at_bounds(compiled_formula, param_values, interval):
        return ParamTupleValidity.invalid(DensityParamConditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
    else:
        return ParamTupleValidity.valid()


def check_cdf_param_tuple_validity(
    compiled_formula: Callable[..., float],
    param_values: tuple[float, ...],
    *,
    interval: tuple[float, float],
    log_density_at_root: float,
    support: tuple[float, float] = (-math.inf, math.inf),
) -> ParamTupleValidity:
    """Check the conditions that the CDF formulas share.

    The conditions are those of `CdfParamConditions`, and for a support with an end also those of
    `CdfSupportEndParamConditions`. A bound may lie at a pole of the density, because the CDF is finite there.

    Args:
        compiled_formula: The formula's compiled ``f(x, c, *param_values)``.
        param_values: The tuple, which ends with ``r``, ``d1`` and ``d2``.
        interval: The tuple's interval ``(a, b)``.
        log_density_at_root: ``log F'(r)`` for the tuple, the log of the normalized density, the CDF's slope at the
            root.
        support: The distribution's support ``(lower end, upper end)``. The default is the whole line.
    """
    d1, d2 = param_values[-2:]
    a, b = interval
    if not (d1 > 0.0 and d2 > 0.0):
        return ParamTupleValidity.invalid(CdfParamConditions.DISTANCES_ARE_POSITIVE)
    elif not (support[0] <= a and b <= support[1]):
        return ParamTupleValidity.invalid(CdfSupportEndParamConditions.INTERVAL_LIES_INSIDE_SUPPORT)
    elif not log_density_at_root >= LOWEST_LOG_DENSITY_AT_ROOT:
        return ParamTupleValidity.invalid(CdfParamConditions.DENSITY_AT_ROOT_IS_LARGE_ENOUGH)
    elif not _has_opposite_signs_at_bounds(compiled_formula, param_values, interval):
        return ParamTupleValidity.invalid(CdfParamConditions.BOUNDS_HAVE_OPPOSITE_SIGNS)
    else:
        return ParamTupleValidity.valid()


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _has_opposite_signs_at_bounds(
    compiled_formula: Callable[..., float], param_values: tuple[float, ...], interval: tuple[float, float]
) -> bool:
    """Return whether ``f`` is negative at one bound of the interval and positive at the other, at ``c = 0``."""
    a, b = interval
    value_at_a = compiled_formula(a, 0.0, *param_values)
    value_at_b = compiled_formula(b, 0.0, *param_values)
    return value_at_a < 0.0 < value_at_b or value_at_b < 0.0 < value_at_a
