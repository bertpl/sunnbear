"""The formula of the Dirichlet eta function changes its sign next to its roots, and its values stay at or below
`HIGHEST_ABS_FUNCTION_VALUE` in size on the deepest waves that an interval can hold."""

import math

import numpy as np
import pytest

from sunnbear._core.problems.core import CRange, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.c_range import c_range_or_rejection_reason

_FORMULA_NUMBER = (2, 7, 13, 5)
# eta is lowest at this x between its roots at -4 and -2.
_X_OF_MINIMUM_BETWEEN_MINUS_4_AND_MINUS_2 = -3.0433


@pytest.mark.parametrize("c", [0.0, 2.0**-10, -(2.0**-10)])
@pytest.mark.parametrize("distance", [2.0**-40, 2.0**-20])
def test_formula_changes_sign_next_to_the_root_at_r(c, distance):
    """Every candidate changes its sign at the root ``r + c``: it rises there, unless ``r`` lies left of the minimum of
    ``eta`` between -4 and -2.

    For a large ``r``, the 2 values of ``eta`` differ by about ``2^-r*ln(2)*distance``, which is far below the spacing
    of the floats next to 1.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r, _, _ = candidate.id.param_values
        direction = math.copysign(1.0, r - _X_OF_MINIMUM_BETWEEN_MINUS_4_AND_MINUS_2)
        assert candidate.xc_fun(r + c - distance, c) * direction < 0.0, candidate.id
        assert candidate.xc_fun(r + c + distance, c) * direction > 0.0, candidate.id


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
