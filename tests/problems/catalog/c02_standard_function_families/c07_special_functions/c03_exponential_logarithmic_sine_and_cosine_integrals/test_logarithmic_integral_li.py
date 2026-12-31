"""The formula of the logarithmic integral li changes sign next to its root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 3, 2)


@pytest.mark.parametrize("relative_root_shift", [0.0, 0.25, -0.25])
def test_formula_changes_sign_next_to_its_root(relative_root_shift):
    """Every candidate is negative 2 ulps below its root and positive 2 ulps above it, also where ``c`` moves the root.

    At the floats directly next to the root, rounding in the root and in the function can decide the sign.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, d1, _ = candidate.id.param_values
        c = relative_root_shift * (d - d1)
        root = 1.0 + (d + c)
        distance_from_root = 2.0 * math.ulp(root)
        assert candidate.xc_fun(root - distance_from_root, c) < 0.0, candidate.id
        assert candidate.xc_fun(root + distance_from_root, c) > 0.0, candidate.id
