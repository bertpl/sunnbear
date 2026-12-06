"""This package holds what the density formulas of every support share.

Every formula of the category is ``p(x - c) - p(r)`` on an interval around the root ``r``, and its parameters end with
``r`` and the 2 distances ``d1`` and ``d2`` from the root to the bounds, in that order.
"""

from .density_difference import density_difference
from .interval_around_root import interval_around_root
from .offset_from_root import offset_from_root
from .param_tuple_validity import LOWEST_LOG_LEVEL, is_density_param_tuple_valid
from .params_and_texts import (
    DENSITY_PARAM_CONDITIONS,
    INTERVAL_AROUND_ROOT_LATEX,
    LOG_RATIO_NOTE,
    OFFSET_FROM_ROOT_NOTE,
    ROOT_AND_DISTANCE_PARAMS,
)

__all__ = [
    "DENSITY_PARAM_CONDITIONS",
    "INTERVAL_AROUND_ROOT_LATEX",
    "LOG_RATIO_NOTE",
    "LOWEST_LOG_LEVEL",
    "OFFSET_FROM_ROOT_NOTE",
    "ROOT_AND_DISTANCE_PARAMS",
    "density_difference",
    "interval_around_root",
    "is_density_param_tuple_valid",
    "offset_from_root",
]
