"""The polylogarithm's formula is positive at its upper bound."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

_FORMULA_NUMBER = (2, 7, 13, 2)


@pytest.mark.parametrize("c", [-0.25, 0.0, 0.25])
def test_formula_is_positive_at_the_upper_bound(c):
    """Every fixed test problem is positive at its upper bound and at the float below it, for every sign of ``c``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        for x in (math.nextafter(candidate.b, -math.inf), candidate.b):
            assert candidate.xc_fun(x, c) > 0.0, candidate.id
