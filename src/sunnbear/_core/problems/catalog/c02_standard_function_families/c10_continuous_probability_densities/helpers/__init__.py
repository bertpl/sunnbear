"""This package holds what the density formulas of every support share.

Every formula of the category is ``p(x - c) - p(r)`` on ``[a, b]``, and its parameters end with ``r``, ``a`` and
``b``, in that order.
"""

from .density_difference import density_difference
from .distance_from_root import distance_from_root
from .param_tuple_validity import LOWEST_LOG_LEVEL, is_density_param_tuple_valid
from .params_and_texts import DENSITY_PARAM_CONDITIONS, DISTANCE_FROM_ROOT_NOTE, LOG_RATIO_NOTE, ROOT_AND_BOUND_PARAMS

__all__ = [
    "DENSITY_PARAM_CONDITIONS",
    "DISTANCE_FROM_ROOT_NOTE",
    "LOG_RATIO_NOTE",
    "LOWEST_LOG_LEVEL",
    "ROOT_AND_BOUND_PARAMS",
    "density_difference",
    "distance_from_root",
    "is_density_param_tuple_valid",
]
