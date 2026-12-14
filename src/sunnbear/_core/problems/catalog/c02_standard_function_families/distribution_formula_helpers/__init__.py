"""This package holds the shared code of the formulas of continuous probability distributions.

A formula of category 2.10, the continuous probability densities, is ``p(y) - p(r)`` on an interval around the root
``r``, with ``p`` a density and ``y`` the position of ``x`` on the distribution's own axis; a formula of category 2.11,
the continuous cumulative distributions, is ``F(y) - F(r)``, with ``F`` a CDF. The parameters of both end with ``r``
and the 2 distances ``d1`` and ``d2`` from the root to the bounds, in that order.

The package holds:

- the interval around the root, and the interval in a support with 2 ends;
- the map of ``x`` onto the density's axis that stretches ``x`` where a shift would move a support end toward the
  nearer bound of the interval, and the offset of ``x`` from the root, which the package re-exports from
  `formula_helpers`, the code that formulas outside the distributions share too;
- the difference of 2 values of a density from their logarithms, also at and past a support end;
- the checks of a parameter tuple;
- the shared parameters and presentation texts.

The mathematics of each distribution lives in `sunnbear._core.utils.math_functions.distributions`.
"""

from sunnbear._core.problems.catalog.c02_standard_function_families.formula_helpers import offset_from_root

from .density_difference import (
    HIGHEST_DENSITY_VALUE,
    density_difference,
    density_difference_off_support,
    power_limit_at_end,
)
from .half_line_support import HALF_LINE_POSITION_LATEX
from .interval_around_root import interval_around_root
from .param_tuple_validity import is_distribution_param_tuple_valid
from .params_and_texts import (
    CDF_DIFFERENCE_NOTE,
    CDF_PARAM_CONDITIONS,
    CDF_SUPPORT_END_NOTE,
    CDF_SUPPORT_END_PARAM_CONDITIONS,
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    LOG_DENSITY_RATIO_NOTE,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAM_NAMES,
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS,
    SHIFTS_OR_STRETCHES_X_LOG_DENSITY_RATIO_NOTE,
    SHIFTS_OR_STRETCHES_X_NOTE,
    SHIFTS_OR_STRETCHES_X_OFFSET_NOTE,
    SUPPORT_END_NOTE,
    SUPPORT_END_PARAM_CONDITIONS,
)
from .periodic_support import PERIODIC_PARAM_CONDITIONS, is_periodic_root_and_interval_valid
from .shifted_or_stretched_position_and_offsets import shifted_or_stretched_position_and_offsets
from .two_ended_support import (
    ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT,
    interval_in_two_ended_support,
    interval_in_two_ended_support_latex,
    position_in_two_ended_support_latex,
)

__all__ = [
    "CDF_DIFFERENCE_NOTE",
    "CDF_PARAM_CONDITIONS",
    "CDF_SUPPORT_END_NOTE",
    "CDF_SUPPORT_END_PARAM_CONDITIONS",
    "DENSITY_PARAM_CONDITIONS",
    "HALF_LINE_POSITION_LATEX",
    "HIGHEST_DENSITY_VALUE",
    "INTERVAL_AROUND_ROOT_LATEX",
    "LOG_DENSITY_RATIO_NOTE",
    "OFFSET_FROM_ROOT_NOTE",
    "PERIODIC_PARAM_CONDITIONS",
    "ROOT_AND_DISTANCE_PARAM_NAMES",
    "ROOT_AND_DISTANCE_PARAM_PRESENTATIONS",
    "ROOT_AND_DISTANCE_PARAM_PRESENTATIONS_IN_TWO_ENDED_SUPPORT",
    "SHIFTS_OR_STRETCHES_X_LOG_DENSITY_RATIO_NOTE",
    "SHIFTS_OR_STRETCHES_X_NOTE",
    "SHIFTS_OR_STRETCHES_X_OFFSET_NOTE",
    "SUPPORT_END_NOTE",
    "SUPPORT_END_PARAM_CONDITIONS",
    "density_difference",
    "density_difference_off_support",
    "interval_around_root",
    "interval_in_two_ended_support",
    "interval_in_two_ended_support_latex",
    "is_distribution_param_tuple_valid",
    "is_periodic_root_and_interval_valid",
    "offset_from_root",
    "position_in_two_ended_support_latex",
    "power_limit_at_end",
    "shifted_or_stretched_position_and_offsets",
]
