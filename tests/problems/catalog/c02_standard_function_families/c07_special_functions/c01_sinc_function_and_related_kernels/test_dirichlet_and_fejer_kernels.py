"""The formulas of the Dirichlet kernel and the Fejér kernel keep their precision next to their first root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_N_FLOATS_PER_SIDE = 10
# The test takes 1 in `_CANDIDATE_STEP` candidates, because testing all of them is slow without numba's compilation.
_CANDIDATE_STEP = 4


# Each kernel falls from the peak at 0 through every level of its formula, down to
# ``x = end_of_fall_in_pi_over_n*pi/n``: the Dirichlet kernel has a minimum below 0 close to ``3*pi/n``, and the Fejér
# kernel is 0 at ``2*pi/n``.
@pytest.mark.parametrize(
    "formula_number, end_of_fall_in_pi_over_n",
    [pytest.param((2, 7, 1, 2), 3.0, id="dirichlet_kernel"), pytest.param((2, 7, 1, 3), 2.0, id="fejer_kernel")],
)
@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_between_2_neighboring_floats_at_its_first_root(
    formula_number, end_of_fall_in_pi_over_n, c
):
    """Each tested candidate is positive at the floats left of its first root, and negative at those right of it.

    Next to a root close to a peak, the kernel changes by less than 1 unit in the last place from 1 float of x to the
    next, so a plain difference of the kernel and the level would be 0 at several floats there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates()[::_CANDIDATE_STEP]:
        n, _, _ = candidate.id.param_values
        left_of_root, right_of_root = c, c + end_of_fall_in_pi_over_n * math.pi / n
        while math.nextafter(left_of_root, math.inf) < right_of_root:
            middle = 0.5 * (left_of_root + right_of_root)
            if candidate.xc_fun(middle, c) > 0.0:
                left_of_root = middle
            else:
                right_of_root = middle
        for _ in range(_N_FLOATS_PER_SIDE):
            assert candidate.xc_fun(left_of_root, c) > 0.0 > candidate.xc_fun(right_of_root, c), candidate.id
            left_of_root = math.nextafter(left_of_root, -math.inf)
            right_of_root = math.nextafter(right_of_root, math.inf)
