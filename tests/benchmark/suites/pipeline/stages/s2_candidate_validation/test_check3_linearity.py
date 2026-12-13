"""`exceeds_max_share_of_c_values_with_linear_f` is true only when f counts as linear, within
`MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR` of the line through its values at the bounds, for more than
`MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` of the values of ``c``."""

import math

import pytest

from sunnbear._core.benchmark.suites.pipeline.diversity_features.feature_vector import SOLVERS_GPQ_LEVELS
from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check3_linearity import (
    MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F,
    exceeds_max_share_of_c_values_with_linear_f,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls


@pytest.mark.parametrize(
    "xc_fun, is_rejected_expected",
    [
        pytest.param(lambda x, c: x - c - 1 / 3, True, id="line"),
        pytest.param(lambda x, c: 3.0 * (x - c) + 0.1, True, id="line_with_another_slope"),
        # a quadratic term 1e-14 * x * x deviates from the line by less than `MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR`,
        # about 9.1e-13, times the rise of 2 between the bounds
        pytest.param(lambda x, c: x - c + 1e-14 * x * x, True, id="curvature_below_the_threshold"),
        # a quadratic term 1e-11 * x * x deviates by more
        pytest.param(lambda x, c: x - c + 1e-11 * x * x, False, id="curvature_above_the_threshold"),
        pytest.param(lambda x, c: x * x * x - c, False, id="cubic"),
        pytest.param(lambda x, c: x - c if abs(x) == 1.0 else math.nan, False, id="nan_between_the_bounds"),
    ],
)
def test_the_check_counts_as_linear_only_a_function_that_deviates_less_than_the_threshold(
    isolated_formula_registry, xc_fun, is_rejected_expected
):
    """A line, or a line plus a quadratic term that keeps it within the threshold, counts as linear at every value of
    ``c``; a function with a larger quadratic term or a NaN value counts as linear at none."""
    # --- arrange ----------------------
    define_formula_cls((99, 911), xc_fun, -1.0, 1.0)
    problem = FormulaRegistry.candidate_from_id("f99.911").calibrated(CRange(c_min=-0.5, c_max=0.5))

    # --- act --------------------------
    is_rejected = exceeds_max_share_of_c_values_with_linear_f(problem)

    # --- assert -----------------------
    assert is_rejected is is_rejected_expected


@pytest.mark.parametrize(
    "n_c_values_with_linear_f, is_rejected_expected",
    [
        (0, False),
        (102, False),
        (103, True),
        (1023, True),
    ],
)
def test_the_check_rejects_a_function_that_is_linear_for_more_than_the_max_share_of_the_values_of_c(
    isolated_formula_registry, n_c_values_with_linear_f, is_rejected_expected
):
    """A function that is linear for 102 of the 1024 values of ``c`` passes, and one that is linear for 103 of them is
    rejected, because 10 % of 1024, 102.4, lies between 102 and 103.

    The largest tuple set holds 1 value of ``v`` in each subinterval of width 1/1024 of ``[0, 1]``, so on the c-range
    ``[0, 1024]`` it holds 1 value of ``c`` in each interval of width 1. f is a line for ``c`` below
    `n_c_values_with_linear_f`, so it is a line at exactly `n_c_values_with_linear_f` values of ``c``.
    """

    # --- arrange ----------------------
    def xc_fun(x, c):
        if c < n_c_values_with_linear_f:
            return x - 1 / 3
        else:
            return x - 1 / 3 + 0.1 * x * x

    define_formula_cls((99, 911), xc_fun, -1.0, 1.0)
    problem = FormulaRegistry.candidate_from_id("f99.911").calibrated(CRange(c_min=0.0, c_max=1024.0))

    # --- act --------------------------
    is_rejected = exceeds_max_share_of_c_values_with_linear_f(problem)

    # --- assert -----------------------
    assert is_rejected is is_rejected_expected


def test_the_max_share_equals_the_lowest_quantile_level_of_the_diversity_features():
    """The linearity check holds `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` as a literal equal to the features' lowest
    quantile level, so a change to those levels fails here."""
    assert min(SOLVERS_GPQ_LEVELS) == MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F
