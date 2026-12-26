"""The formulas whose zeros are the multiples of a half period change their sign at their first 2, middle and last
roots."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry


def _half_period_of_sn(m1: float) -> mpmath.mpf:
    """Return the half period of the Jacobi elliptic function sn for the complementary parameter ``m1``."""
    return mpmath.pi / mpmath.agm(1, mpmath.sqrt(m1))


# Each entry holds a formula's number, its half period as a function of its 1st parameter, and the smallest distance
# from a root at which the test checks the sign. The roots of sn reach so far from 0 that a distance of 1e-6 would be
# lost in the float64 spacing of x.
@pytest.mark.parametrize(
    "formula_number, half_period_function, smallest_distance",
    [
        pytest.param((2, 7, 8, 1), lambda q: mpmath.pi, 1e-6, id="jacobi_theta_function"),
        pytest.param((2, 7, 9, 1), _half_period_of_sn, 1e-4, id="jacobi_elliptic_function_sn"),
        pytest.param((2, 7, 10, 3), lambda s: mpmath.pi, 1e-6, id="clausen_function"),
    ],
)
@pytest.mark.parametrize("c", [0.0, 0.1])
def test_formula_changes_sign_at_its_first_middle_and_last_roots(
    formula_number, half_period_function, smallest_distance, c
):
    """Every candidate changes its sign at its first 2 roots, its middle root and its last root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        first_param, n, _, _ = candidate.id.param_values
        for i_root in {0.0, min(1.0, 2.0 * n), n, 2.0 * n}:
            # f is positive right of an even multiple of the half period, and negative right of an odd one
            sign_right_of_root = 1.0 - 2.0 * (i_root % 2.0)
            for distance in (smallest_distance, 0.5, 1.5):
                with mpmath.workdps(40):
                    root = i_root * half_period_function(first_param) + c
                    x_right, x_left = float(root + distance), float(root - distance)
                assert candidate.xc_fun(x_right, c) * sign_right_of_root > 0.0, (candidate.id, i_root)
                assert candidate.xc_fun(x_left, c) * sign_right_of_root < 0.0, (candidate.id, i_root)
