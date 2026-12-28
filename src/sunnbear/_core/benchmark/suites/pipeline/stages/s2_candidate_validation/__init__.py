"""Candidate validation, the second stage of the benchmark suite pipeline, keeps the candidates that pass every check.

The checks run in sequence, cheapest first, and a candidate is rejected by its first failed check:

1. the bound-to-width ratio check, `exceeds_max_valid_interval_bound_to_width_ratio`, which rejects an interval that
   lies far from 0;
2. c-range calibration, in `check2_c_range_calibration`, which finds the range within which the benchmark samples
   ``c``, and rejects a candidate for which it finds none;
3. the check of the function values inside the interval, in `check3_function_values_inside_interval`, which rejects a
   candidate whose ``abs(f)`` exceeds `HIGHEST_ABS_FUNCTION_VALUE` there;
4. the linearity check, in `check4_linearity`, which rejects a candidate whose function is a straight line in
   float64 for too many values of ``c``;
5. the bisection count check, in `check5_bisection_count`, which rejects a candidate on which `Bisection` does not
   converge in exactly `DEFAULT_N_BISECTION_FEVALS` evaluations at every tuple of the benchmark;
6. the snuffled diagnostics check, in `check6_snuffled_diagnostics`, which rejects a candidate when snuffled's analysis
   finds a problem at any of the tuples that it samples, more densely near the ends of the c-range.

`CandidateValidationStage` runs the checks. It rejects each candidate that fails a check, with the check's reason, and
stores the c-range of each valid candidate.

`CandidateValidationSettings` gathers the checks' settings in 1 object.
"""

from .check2_c_range_calibration import CRangeCondition, EndpointValueRatios, calibrate_c_range
from .check3_function_values_inside_interval import are_function_values_within_limit_inside_interval
from .check4_linearity import exceeds_max_share_of_c_values_with_linear_f
from .check5_bisection_count import is_bisection_count_exact
from .check6_snuffled_diagnostics import find_snuffled_rejection_reason
from .settings import CandidateValidationSettings
from .stage import CandidateValidationStage
