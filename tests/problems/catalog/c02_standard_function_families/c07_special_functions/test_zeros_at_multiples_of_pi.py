"""The formulas whose zeros are the multiples of pi change their sign at their first 2, middle and last roots."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry


@pytest.mark.parametrize(
    "formula_number",
    [
        pytest.param((2, 7, 8, 1), id="jacobi_theta_function"),
        pytest.param((2, 7, 10, 1), id="clausen_function"),
    ],
)
@pytest.mark.parametrize("c", [0.0, 0.1])
def test_formula_changes_sign_at_its_first_middle_and_last_roots(formula_number, c):
    """Every candidate changes its sign at its first 2 roots, its middle root and its last root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        _, n, _, _ = candidate.id.param_values
        for i_root in {0.0, min(1.0, 2.0 * n), n, 2.0 * n}:
            root = i_root * math.pi + c
            # f is positive right of an even multiple of pi, and negative right of an odd one
            sign_right_of_root = 1.0 - 2.0 * (i_root % 2.0)
            for distance in (1e-6, 0.5, 1.5):
                assert candidate.xc_fun(root + distance, c) * sign_right_of_root > 0.0, (candidate.id, i_root)
                assert candidate.xc_fun(root - distance, c) * sign_right_of_root < 0.0, (candidate.id, i_root)
