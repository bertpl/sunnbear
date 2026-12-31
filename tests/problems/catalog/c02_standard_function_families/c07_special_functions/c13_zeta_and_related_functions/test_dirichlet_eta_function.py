"""The values of the Dirichlet eta function's formula stay at or below `HIGHEST_ABS_FUNCTION_VALUE` in size on the
deepest waves that an interval can hold."""

import numpy as np

from sunnbear._core.problems.core import CRange, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.c_range import c_range_or_rejection_reason

_FORMULA_NUMBER = (2, 7, 13, 5)


def test_function_values_stay_within_the_limit_on_the_deepest_waves():
    """Over the c-range, ``|f|`` stays at or below `HIGHEST_ABS_FUNCTION_VALUE` on the 2 deepest waves of the interval
    with the lowest valid lower bound, and a slightly lower bound is not valid."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)
    param_values = (-2.0, 121.9, 4.0)
    candidate = formula.build_candidate(param_values)
    c_range = c_range_or_rejection_reason(candidate)

    # --- act / assert -----------------
    assert isinstance(c_range, CRange)
    highest_abs_value = max(
        abs(candidate.xc_fun(float(x), float(c)))
        for x in np.linspace(candidate.a, candidate.a + 4.0, 200)
        for c in np.linspace(c_range.c_min, c_range.c_max, 20)
    )
    assert formula.check_param_tuple_validity(*param_values)
    assert not formula.check_param_tuple_validity(-2.0, 122.1, 4.0)
    assert 1e138 < highest_abs_value <= HIGHEST_ABS_FUNCTION_VALUE
