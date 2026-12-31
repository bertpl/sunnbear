"""The values of Stirling's approximation stay at or below `HIGHEST_ABS_FUNCTION_VALUE`."""

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

_FORMULA_NUMBER = (2, 7, 2, 2)


def test_highest_value_is_within_the_limit():
    """Every fixed test problem's highest value, at the upper bound and the lowest possible ``c``, is at most
    `HIGHEST_ABS_FUNCTION_VALUE`."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        r, b = candidate.id.param_values
        assert candidate.xc_fun(b, -r) <= HIGHEST_ABS_FUNCTION_VALUE, candidate.id
