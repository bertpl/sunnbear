"""The formula of the Jacobi elliptic function sn changes its sign at its first 2, middle and last roots."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry


@pytest.mark.parametrize("c", [0.0, 0.1])
def test_formula_changes_sign_at_its_first_middle_and_last_roots(c):
    """Every candidate changes its sign at its first 2 roots, its middle root and its last root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 7, 9, 1))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        m1, n, _, _ = candidate.id.param_values
        with mpmath.workdps(40):
            half_period = mpmath.pi / mpmath.agm(1, mpmath.sqrt(m1))
        for i_root in {0.0, min(1.0, 2.0 * n), n, 2.0 * n}:
            # f is positive right of an even multiple of the half period, and negative right of an odd one
            sign_right_of_root = 1.0 - 2.0 * (i_root % 2.0)
            for distance in (1e-4, 0.5, 1.5):
                with mpmath.workdps(40):
                    root = i_root * half_period + c
                    x_right, x_left = float(root + distance), float(root - distance)
                assert candidate.xc_fun(x_right, c) * sign_right_of_root > 0.0, (candidate.id, i_root)
                assert candidate.xc_fun(x_left, c) * sign_right_of_root < 0.0, (candidate.id, i_root)
