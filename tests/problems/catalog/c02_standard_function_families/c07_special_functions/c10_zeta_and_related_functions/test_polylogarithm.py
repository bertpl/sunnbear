"""The polylogarithm's formula stays finite up to the upper bound."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 10, 2)


@pytest.mark.parametrize("c", [-0.25, 0.0, 0.25])
def test_formula_is_finite_up_to_the_upper_bound(c):
    """Every candidate is positive and finite at its upper bound and at the float below it, for every sign of ``c``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        for x in (math.nextafter(candidate.b, -math.inf), candidate.b):
            assert 0.0 < candidate.xc_fun(x, c) < math.inf, candidate.id
