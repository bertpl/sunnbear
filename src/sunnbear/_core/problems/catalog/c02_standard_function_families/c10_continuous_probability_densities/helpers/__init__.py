"""This package holds the code that the density formulas share, whatever their support.

Every formula of the category is ``p(y) - p(r)`` on an interval around the root ``r``, with ``y`` the position of
``x`` on the density's own axis, and its parameters end with ``r`` and the 2 distances ``d1`` and ``d2`` from the root
to the bounds, in that order.
"""

from .density_difference import (
    HIGHEST_DENSITY_VALUE,
    density_difference,
    density_difference_off_support,
    power_limit_at_end,
)
from .domain_aware_position_and_offsets import domain_aware_position_and_offsets
from .interval_around_root import interval_around_root
from .log_position_ratio import log_position_ratio
from .offset_from_root import offset_from_root
from .param_tuple_validity import is_density_param_tuple_valid
from .params_and_texts import (
    DENSITY_PARAM_CONDITIONS,
    DOMAIN_AWARE_LOG_RATIO_NOTE,
    DOMAIN_AWARE_NOTE,
    DOMAIN_AWARE_OFFSET_NOTE,
    INTERVAL_AROUND_ROOT_LATEX,
    LOG_RATIO_NOTE,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAMS,
    SUPPORT_END_NOTE,
    SUPPORT_END_PARAM_CONDITIONS,
)

__all__ = [
    "DENSITY_PARAM_CONDITIONS",
    "DOMAIN_AWARE_LOG_RATIO_NOTE",
    "DOMAIN_AWARE_NOTE",
    "DOMAIN_AWARE_OFFSET_NOTE",
    "HIGHEST_DENSITY_VALUE",
    "INTERVAL_AROUND_ROOT_LATEX",
    "LOG_RATIO_NOTE",
    "OFFSET_FROM_ROOT_NOTE",
    "ROOT_AND_DISTANCE_PARAMS",
    "SUPPORT_END_NOTE",
    "SUPPORT_END_PARAM_CONDITIONS",
    "density_difference",
    "density_difference_off_support",
    "domain_aware_position_and_offsets",
    "interval_around_root",
    "is_density_param_tuple_valid",
    "log_position_ratio",
    "offset_from_root",
    "power_limit_at_end",
]
