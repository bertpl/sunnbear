"""The formula of Stirling's approximation has opposite signs at the floats next to its root, and its values stay at or
below `HIGHEST_ABS_FUNCTION_VALUE`."""

import math

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE

_FORMULA_NUMBER = (2, 7, 2, 2)


def test_formula_has_opposite_signs_at_the_floats_next_to_its_root():
    """At ``c = 0``, every candidate is 0 at its root, negative at the float below it and positive at the one above."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r, _ = candidate.id.param_values
        assert candidate.xc_fun(r, 0.0) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(r, 0.0), 0.0) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(r, math.inf), 0.0) > 0.0, candidate.id


def test_highest_value_is_within_the_limit():
    """Every candidate's highest value, at the upper bound and the lowest possible ``c``, is at most
    `HIGHEST_ABS_FUNCTION_VALUE`."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r, b = candidate.id.param_values
        assert candidate.xc_fun(b, -r) <= HIGHEST_ABS_FUNCTION_VALUE, candidate.id
