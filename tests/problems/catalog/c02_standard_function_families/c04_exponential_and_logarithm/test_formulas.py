"""`Logarithm` maps its bounds to -1 and 1 for every ``d``."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems


@pytest.mark.parametrize("c", [0.0, 0.5, -0.5])
def test_logarithm_is_minus_1_plus_c_and_1_plus_c_at_its_bounds_and_0_at_its_root(c):
    """For every ``d``, `Logarithm` takes these values, each to within 1e-15:

    - ``-1 + c`` at ``x = d``;
    - ``1 + c`` at ``x = 1``;
    - 0 at its root ``x = d^((1 + c)/2)``.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 4, 2))

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        d = candidate.a
        root = d ** ((1.0 + c) / 2.0)
        assert candidate.xc_fun(d, c) == pytest.approx(-1.0 + c, abs=1e-15), candidate.id
        assert candidate.xc_fun(1.0, c) == pytest.approx(1.0 + c, abs=1e-15), candidate.id
        assert candidate.xc_fun(root, c) == pytest.approx(0.0, abs=1e-15), candidate.id
