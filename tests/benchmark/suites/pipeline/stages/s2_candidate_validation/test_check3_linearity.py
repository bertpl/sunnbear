"""`is_straight_line` is true only when f deviates from the line through its values at the bounds by less than
`MAX_RELATIVE_DEVIATION_COUNTED_AS_LINEAR` times ``abs(f(b, c) - f(a, c))`` at every tuple."""

import math

import pytest

from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check3_linearity import (
    is_straight_line,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls


@pytest.mark.parametrize(
    "xc_fun, is_line_expected",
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
def test_the_check_counts_as_a_line_only_a_function_that_deviates_less_than_the_threshold(
    isolated_formula_registry, xc_fun, is_line_expected
):
    """A line, or a line plus a quadratic term that keeps it within the threshold, counts as a line; a function with a
    larger quadratic term or a NaN value does not."""
    # --- arrange ----------------------
    define_formula_cls((99, 911), xc_fun, -1.0, 1.0)
    problem = FormulaRegistry.candidate_from_id("f99.911").calibrated(CRange(c_min=-0.5, c_max=0.5))

    # --- act --------------------------
    is_line = is_straight_line(problem)

    # --- assert -----------------------
    assert is_line is is_line_expected
