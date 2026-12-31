"""The Lanczos kernel's formula keeps its precision next to its root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 1, 4)


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
def test_formula_changes_sign_next_to_its_root(c):
    """Every candidate has opposite signs 2 ulps below and 2 ulps above its root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n, r, _ = candidate.id.param_values
        if r > 0.0:
            root = r + c
        else:
            root = n + r + c
        distance = 2.0 * math.ulp(root)
        value_left, value_right = candidate.xc_fun(root - distance, c), candidate.xc_fun(root + distance, c)
        assert min(value_left, value_right) < 0.0 < max(value_left, value_right), candidate.id
