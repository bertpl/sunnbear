"""The formula of the exponential integral E_n changes sign at its root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 3, 5)


@pytest.mark.parametrize("c_over_r", [0.0, 0.25, -0.25])
def test_formula_changes_sign_next_to_its_root(c_over_r):
    """Every candidate is positive 2 ulps below its root and negative 2 ulps above it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[1]
        c = c_over_r * r
        root = r + c
        distance = 2.0 * math.ulp(root)
        assert candidate.xc_fun(root - distance, c) > 0.0 > candidate.xc_fun(root + distance, c), candidate.id
