"""`are_function_values_within_limit_inside_interval` is true only when ``abs(f)`` stays within the limit at every
x-value that the check evaluates, at both ends of the c-range."""

import math

import pytest

from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation.check3_function_values_inside_interval import (  # noqa: E501
    are_function_values_within_limit_inside_interval,
)
from sunnbear._core.problems.core import CRange, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls


def _peak(x: float, *, center: float, width: float, height: float) -> float:
    """Return the value at `x` of a peak that is `height` high and centered at `center`.

    The values rise toward the center even at x-values many times `width` away from it.
    """
    return height / (1.0 + ((x - center) / width) ** 2)


@pytest.mark.parametrize(
    "xc_fun, is_within_limit_expected",
    [
        pytest.param(lambda x, c: x - c, True, id="line"),
        # the grid holds x = 0
        pytest.param(lambda x, c: HIGHEST_ABS_FUNCTION_VALUE if x == 0.0 else x - c, True, id="value_at_the_limit"),
        pytest.param(lambda x, c: 1e151 if -0.9 < x < -0.7 else x - c, False, id="value_above_the_limit"),
        pytest.param(lambda x, c: -1e151 if -0.9 < x < -0.7 else x - c, False, id="value_below_minus_the_limit"),
        pytest.param(lambda x, c: math.inf if -0.9 < x < -0.7 else x - c, False, id="inf"),
        pytest.param(lambda x, c: math.nan if -0.9 < x < -0.7 else x - c, False, id="nan"),
        pytest.param(lambda x, c: 1 / 0 if -0.9 < x < -0.7 else x - c, False, id="f_raises"),
        # f is above the limit at 1 end of the c-range only
        pytest.param(lambda x, c: 1e151 if c < -0.4 and abs(x) < 0.5 else x - c, False, id="only_at_c_min"),
        pytest.param(lambda x, c: 1e151 if c > 0.4 and abs(x) < 0.5 else x - c, False, id="only_at_c_max"),
        # f is above the limit only between a bound and the evenly spaced x-value closest to that bound
        pytest.param(lambda x, c: 1e151 if -1.0 < x < -1.0 + 1e-8 else x - c, False, id="next_to_the_lower_bound"),
        pytest.param(lambda x, c: 1e151 if 1.0 - 1e-8 < x < 1.0 else x - c, False, id="next_to_the_upper_bound"),
        # only the refinements come close enough to the peak, because its width is far below the grid's steps
        pytest.param(
            lambda x, c: x - c + _peak(x, center=0.3, width=1e-5, height=1.1e150), False, id="peak_between_grid_values"
        ),
        pytest.param(
            lambda x, c: x - c + _peak(x, center=0.3, width=1e-5, height=0.9e150), True, id="peak_below_the_limit"
        ),
    ],
)
def test_the_check_accepts_only_a_problem_whose_function_values_are_within_the_limit(
    isolated_formula_registry, xc_fun, is_within_limit_expected
):
    """A value above the limit, a NaN or infinite value, or an x-value at which f raises fails the check."""
    # --- arrange ----------------------
    define_formula_cls((99, 911), xc_fun, -1.0, 1.0)
    problem = FormulaRegistry.candidate_from_id("f99.911").calibrated(CRange(c_min=-0.5, c_max=0.5))

    # --- act --------------------------
    is_within_limit = are_function_values_within_limit_inside_interval(problem)

    # --- assert -----------------------
    assert is_within_limit is is_within_limit_expected


# for (-5.0, -1.8), a + (b - a) rounds to a value above b
@pytest.mark.parametrize("a, b", [(-1.0, 1.0), (-5.0, -1.8)])
def test_the_check_evaluates_f_only_in_the_interval(isolated_formula_registry, a, b):
    """No x-value lies outside the interval, where f may be undefined."""
    # --- arrange ----------------------
    evaluated_x_values = []

    def xc_fun(x, c):
        evaluated_x_values.append(x)
        return x - c

    define_formula_cls((99, 911), xc_fun, a, b)
    problem = FormulaRegistry.candidate_from_id("f99.911").calibrated(CRange(c_min=-0.5, c_max=0.5))

    # --- act --------------------------
    are_function_values_within_limit_inside_interval(problem)

    # --- assert -----------------------
    assert min(evaluated_x_values) == a
    assert max(evaluated_x_values) == b
