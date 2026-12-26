"""The Dirichlet kernel's formula keeps its precision next to its first root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 1, 2)
_N_FLOATS_PER_SIDE = 10


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_between_2_neighboring_floats_at_its_first_root(c):
    """Every candidate is positive at the floats left of its first root, and negative at those right of it.

    Next to a root close to a peak, the kernel changes by less than 1 unit in the last place from 1 float of x to the
    next, so a plain difference of the kernel and the level would be 0 at several floats there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n, _, _ = candidate.id.param_values
        # the kernel falls from the peak at 0 through the level, to a minimum below 0 close to 3*pi/n
        left_of_root, right_of_root = c, c + 3.0 * math.pi / n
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
