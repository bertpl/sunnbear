"""This package holds the shared code of the formulas of continuous probability distributions.

The formulas belong to 2 categories, with ``u`` the position of ``x`` on the distribution's own axis:

- a formula of the category "Continuous probability densities" is ``p(u) - p(r)``, with ``p`` a density;
- a formula of the category "Continuous cumulative distributions" is ``F(u) - F(r)``, with ``F`` a CDF.

Both are defined on an interval around the root ``r``. In both categories, the last parameters of a formula are ``r``
and the 2 distances ``d1`` and ``d2`` from the root to the bounds, in that order.

The package holds:

- the interval around the root, the largest distance from the root to a bound along a tail, and the interval in a
  support with 2 ends;
- the difference of 2 values of a density from their logarithms, also at and past a support end;
- the shared parameter conditions, and the check of a parameter tuple;
- the shared parameters and presentation texts.

For a support with an end, the package `shift_or_stretch_helpers` holds the map of ``x`` onto the distribution's own
axis. The mathematics of each distribution lives in `sunnbear._core.utils.math_functions.distributions`.
"""

from .density_difference import (
    HIGHEST_DENSITY_VALUE,
    density_difference,
    density_difference_off_support,
    power_limit_at_end,
)
from .interval_around_root import HIGHEST_LOG10_DISTANCE_ALONG_TAIL, interval_around_root
from .param_conditions import (
    CDFParamConditions,
    CDFSupportEndParamConditions,
    DensityParamConditions,
    DensityPoleParamConditions,
    DensityRootAwayFromOriginParamConditions,
    DensitySupportEndParamConditions,
    PeriodicDensityParamConditions,
)
from .param_tuple_validity import check_distribution_param_tuple_validity
from .params_and_texts import (
    CDF_DIFFERENCE_NOTE,
    CDF_SUPPORT_END_NOTE,
    HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK,
    INTERVAL_AROUND_ROOT_LATEX,
    LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    ROOT_MOVES_BY_C_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    log_density_ratio_note,
)
from .two_ended_support import (
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
)

__all__ = [
    "CDF_DIFFERENCE_NOTE",
    "CDF_SUPPORT_END_NOTE",
    "HARDER_WHEN_INTERVAL_EXTENDS_INTO_TAIL_REMARK",
    "HIGHEST_DENSITY_VALUE",
    "HIGHEST_LOG10_DISTANCE_ALONG_TAIL",
    "INTERVAL_AROUND_ROOT_LATEX",
    "LEVELS_OFF_FOR_WIDEST_INTERVALS_REMARK",
    "OFFSET_FROM_ROOT_NOTE",
    "ROOT_AND_DISTANCE_PARAM_NAMES",
    "ROOT_AND_DISTANCE_PARAM_PRESENTATIONS",
    "ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT",
    "ROOT_MOVES_BY_C_NOTE",
    "SHIFTS_OR_STRETCHES_X_NOTE",
    "SHIFTS_OR_STRETCHES_X_OFFSET_NOTE",
    "SUPPORT_END_NOTE",
    "CDFParamConditions",
    "CDFSupportEndParamConditions",
    "DensityParamConditions",
    "DensityPoleParamConditions",
    "DensityRootAwayFromOriginParamConditions",
    "DensitySupportEndParamConditions",
    "PeriodicDensityParamConditions",
    "check_distribution_param_tuple_validity",
    "density_difference",
    "density_difference_off_support",
    "interval_around_root",
    "interval_in_two_ended_support",
    "interval_in_two_ended_support_latex",
    "log_density_ratio_note",
    "power_limit_at_end",
]
