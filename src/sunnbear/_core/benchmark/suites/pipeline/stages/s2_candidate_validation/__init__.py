"""Candidate validation, the second stage of the benchmark suite pipeline, keeps the candidates that pass every check.

The checks run in sequence, cheapest first, and a candidate is rejected by its first failed check:

1. the bound-to-width ratio check, in `check1_bound_to_width_ratio`, which rejects an interval that lies far from 0;
2. c-range calibration, in `check2_c_range_calibration`, which finds the range within which the benchmark samples
   ``c``, and rejects a candidate for which it finds none;
3. the linearity check, in `check3_linearity`, which rejects a candidate whose function is a straight line in
   float64 for too many values of ``c``;
4. the bisection count check, in `check4_bisection_count`, which rejects a candidate on which `Bisection` does not
   converge in exactly `DEFAULT_N_BISECTION_FEVALS` evaluations at every tuple of the benchmark;
5. the snuffled diagnostics check, in `check5_snuffled_diagnostics`, which rejects a candidate when snuffled's analysis
   finds a problem at any of the tuples that it samples, more densely near the ends of the c-range.

`CandidateValidationStage` runs the checks. It rejects each candidate that fails a check, with the check's reason, and
stores the c-range of each valid candidate.

`CandidateValidationSettings` gathers the checks' settings for a reader.
"""

from .check2_c_range_calibration import CRangeCondition, EndpointValueRatios, calibrate_c_range
from .check3_linearity import exceeds_max_share_of_c_values_with_linear_f
from .check4_bisection_count import is_bisection_count_exact
from .check5_snuffled_diagnostics import find_snuffled_rejection_reason
from .settings import CandidateValidationSettings
from .stage import CandidateValidationStage
