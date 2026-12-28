"""`CandidateValidationSettings` gathers the settings of candidate validation's checks in 1 object.

Each setting is a constant that a check's module applies, or is computed from one. The constant's value is explained
where the constant is defined, or in the module that applies the constant.
"""

from dataclasses import dataclass, field

from sunnbear._core.benchmark.suites.pipeline.snuffled_analysis import MAX_ZERO_WIDTH_IN_XTOL
from sunnbear._core.utils.interval_bound_to_width_ratio import MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE

from .check2_c_range_calibration import (
    FIRST_PROBE_GRID_INDEX,
    GRID_STEPS_PER_DOUBLING,
    MAX_LOG2_SIDE_RATIO,
    MIN_C_RANGE_WIDTH,
    MIN_ENDPOINT_VALUE_RATIO,
    CRangeSideSearch,
)
from .check4_linearity import MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR, MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F


# ==================================================================================================
#  CandidateValidationSettings
# ==================================================================================================
@dataclass(frozen=True)
class CandidateValidationSettings:
    """`CandidateValidationSettings` holds the settings of candidate validation's checks.

    The settings are fixed, so the class takes no arguments. Settings that only limit how much work a check does, such
    as how often the search for the c-range doubles ``abs(c)``, are not included.

    Attributes:
        max_interval_bound_to_width_ratio: The largest bound-to-width ratio ``max(abs(a), abs(b)) / (b - a)`` of a
            valid interval.
        min_endpoint_value_ratio: The value that ``f(a, c)/f(a, 0)`` and ``f(b, c)/f(b, 0)`` of a valid test problem
            both exceed, at every value of ``c`` that a benchmark run samples.
        max_abs_function_value: The largest ``abs(f)`` that the checks accept. They apply it:

            - at both bounds of the interval, for every value of ``c`` that a benchmark run samples;
            - at x-values between the bounds, for the values of ``c`` at both ends of the c-range.
        c_grid_steps_per_doubling: The bounds of a c-range lie on a grid with this many values per doubling of
            ``abs(c)``.
        first_probed_abs_c: The search for the c-range starts at this ``abs(c)``, on each side of ``c = 0``.
        max_c_range_side_ratio: The wider side of a c-range is at most this many times as wide as the narrower side.
        min_c_range_width: The width of the narrowest valid c-range.
        max_relative_deviation_counted_as_linear: The function counts as a straight line at a value of ``c`` where it
            deviates from the line through its endpoint values by less than this fraction of
            ``abs(f(b, c) - f(a, c))``.
        max_share_of_c_values_with_linear_f: The largest share of the values of ``c`` of the largest Monte Carlo tuple
            set at which a valid test problem's function may count as a straight line.
        max_zero_width_in_xtol: The widest stretch around a root on which a valid test problem's function may be
            exactly 0, as a fraction of `xtol`.
    """

    max_interval_bound_to_width_ratio: float = field(default=MAX_VALID_INTERVAL_BOUND_TO_WIDTH_RATIO, init=False)
    min_endpoint_value_ratio: float = field(default=MIN_ENDPOINT_VALUE_RATIO, init=False)
    max_abs_function_value: float = field(default=HIGHEST_ABS_FUNCTION_VALUE, init=False)
    c_grid_steps_per_doubling: int = field(default=GRID_STEPS_PER_DOUBLING, init=False)
    first_probed_abs_c: float = field(default=CRangeSideSearch.abs_c_of_grid_index(FIRST_PROBE_GRID_INDEX), init=False)
    max_c_range_side_ratio: float = field(default=2.0**MAX_LOG2_SIDE_RATIO, init=False)
    min_c_range_width: float = field(default=MIN_C_RANGE_WIDTH, init=False)
    max_relative_deviation_counted_as_linear: float = field(
        default=MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR, init=False
    )
    max_share_of_c_values_with_linear_f: float = field(default=MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F, init=False)
    max_zero_width_in_xtol: float = field(default=MAX_ZERO_WIDTH_IN_XTOL, init=False)
