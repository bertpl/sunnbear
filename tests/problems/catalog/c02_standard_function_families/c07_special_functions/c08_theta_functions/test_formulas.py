"""The formula of the Jacobi theta function changes its sign at each of its roots, and nowhere else."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 8, 1)


@pytest.mark.parametrize("c", [0.0, 0.1])
def test_formula_changes_sign_at_each_multiple_of_pi(c):
    """Every candidate changes its sign within 1e-6 of its first 2 roots, its middle root and its last root, and has the
    same sign between 2 neighboring roots."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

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
