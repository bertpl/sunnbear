"""The formulas of the Jacobi elliptic functions cn and dn change their sign at their roots."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import cn_root, dn_root

# Each entry holds the number of a formula, and the function that gives its roots.
_FORMULAS = [
    pytest.param((2, 7, 11, 2), cn_root, id="cn"),
    pytest.param((2, 7, 11, 3), dn_root, id="dn"),
]


@pytest.mark.parametrize("formula_number, root_of", _FORMULAS)
@pytest.mark.parametrize("c", [0.0, 0.1])
def test_formula_changes_sign_at_its_first_middle_and_last_roots(formula_number, root_of, c):
    """Every candidate changes its sign within 4 ulps of its first 2 roots, its middle root and its last root, and keeps
    the new sign up to halfway to the closest other root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n = int(candidate.id.param_values[1])
        for i_root in {0, min(1, 2 * n), n, 2 * n}:
            # f is negative right of a root with an even index, and positive right of one with an odd index
            sign_right_of_root = 2.0 * (i_root % 2) - 1.0
            with mpmath.workdps(40):
                previous_root, root, next_root = (
                    root_of(candidate.id.param_values, i) + c for i in (i_root - 1, i_root, i_root + 1)
                )
                distance_to_closest_root = min(root - previous_root, next_root - root)
                for distance in (4.0 * math.ulp(float(root)), 0.5 * distance_to_closest_root):
                    x_left, x_right = float(root - distance), float(root + distance)
                    assert candidate.xc_fun(x_right, c) * sign_right_of_root > 0.0, (candidate.id, i_root, distance)
                    assert candidate.xc_fun(x_left, c) * sign_right_of_root < 0.0, (candidate.id, i_root, distance)
