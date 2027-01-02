"""A formula whose values are largest inside the interval has a parameter condition that keeps them at or below
`HIGHEST_ABS_FUNCTION_VALUE`, because the search for the c-range checks only the interval's bounds."""

import numpy as np
import pytest

from sunnbear._core.problems.core import CandidateTestProblem, CRange, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.c_range import c_range_or_rejection_reason


def _highest_abs_values(candidate: CandidateTestProblem, c_range: CRange) -> tuple[float, float]:
    """Return the highest ``|f|`` on a grid inside the interval, and the highest one at its bounds, over the c-range."""
    f, a, b = candidate.xc_fun, candidate.a, candidate.b
    c_values = [float(c) for c in np.linspace(c_range.c_min, c_range.c_max, 5)]
    # unlike Python's `max`, `np.max` returns NaN if any value is NaN, and a NaN then fails the tests
    highest_inside = np.max([abs(f(float(x), c)) for x in np.linspace(a, b, 53)[1:-1] for c in c_values])
    highest_at_bounds = np.max([abs(f(bound, c)) for bound in (a, b) for c in c_values])
    return float(highest_inside), float(highest_at_bounds)


@pytest.mark.parametrize(
    "formula_number, last_valid_params, first_invalid_params",
    [
        pytest.param((2, 7, 13, 1), (-152.0, 0.0, -1.5, 1.5), (-154.0, 0.0, -1.5, 1.5), id="riemann_zeta_function"),
        pytest.param((3, 1, 4, 2), (100.0, 376.0), (100.0, 377.0), id="sawtooth_power"),
    ],
)
def test_a_formula_with_large_values_inside_the_interval_limits_them_itself(
    formula_number, last_valid_params, first_invalid_params
):
    """The last valid parameter values keep ``|f|`` at or below `HIGHEST_ABS_FUNCTION_VALUE` inside the interval, where
    ``|f|`` can be larger than at the bounds, and the next parameter values are not valid."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidate = formula.build_candidate(last_valid_params)

    # --- act --------------------------
    highest_inside, highest_at_bounds = _highest_abs_values(candidate, c_range_or_rejection_reason(candidate))

    # --- assert -----------------------
    assert formula.check_param_tuple_validity(*last_valid_params)
    assert not formula.check_param_tuple_validity(*first_invalid_params)
    assert highest_at_bounds < highest_inside <= HIGHEST_ABS_FUNCTION_VALUE
