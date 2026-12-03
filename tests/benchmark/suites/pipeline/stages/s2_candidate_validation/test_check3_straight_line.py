"""`is_straight_line` is true only when f deviates from the line through its values at the bounds by less than
`MAX_RELATIVE_STRAIGHT_LINE_DEVIATION` at every tuple."""

import math

import pytest

from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check3_straight_line import (
    is_straight_line,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls


@pytest.mark.parametrize(
    "xc_fun, is_line_expected",
    [
        pytest.param(lambda x, c: x - c - 1 / 3, True, id="line"),
        pytest.param(lambda x, c: 3.0 * (x - c) + 0.1, True, id="line_with_another_slope"),
        # a curvature of 1e-14 lies below `MAX_RELATIVE_STRAIGHT_LINE_DEVIATION`, about 9.1e-13
        pytest.param(lambda x, c: x - c + 1e-14 * x * x, True, id="curvature_below_the_threshold"),
        # a curvature of 1e-11 lies above it
        pytest.param(lambda x, c: x - c + 1e-11 * x * x, False, id="curvature_above_the_threshold"),
        pytest.param(lambda x, c: x * x * x - c, False, id="cubic"),
        pytest.param(lambda x, c: x - c if abs(x) == 1.0 else math.nan, False, id="nan_between_the_bounds"),
    ],
)
def test_the_check_accepts_as_a_line_only_a_function_that_deviates_less_than_the_threshold(
    isolated_formula_registry, xc_fun, is_line_expected
):
    """A line, or a function whose curvature lies below `MAX_RELATIVE_STRAIGHT_LINE_DEVIATION`, counts as a line; a
    function with a larger curvature or a NaN value does not."""
    # --- arrange ----------------------
    define_formula_cls((99, 911), xc_fun, -1.0, 1.0)
    problem = FormulaRegistry.candidate_from_id("f99.911").calibrated(CRange(c_min=-0.5, c_max=0.5))

    # --- act --------------------------
    is_line = is_straight_line(problem)

    # --- assert -----------------------
    assert is_line is is_line_expected
