"""The formula of the logarithmic integral li agrees with mpmath, also next to its root and next to the singularity."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

_FORMULA_NUMBER = (2, 7, 3, 2)


@pytest.mark.parametrize("relative_root_shift", [0.0, 0.25, -0.25])
def test_formula_agrees_with_mpmath(relative_root_shift):
    """The formula is within a relative error of 1e-13 of mpmath, at each recipe's first, middle and last tuple."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        d, d1, b = candidate.id.param_values
        c = relative_root_shift * (d - d1)
        root_distance_from_singularity = d + c
        for distance_from_singularity in (
            d1,
            0.5 * (d1 + root_distance_from_singularity),
            root_distance_from_singularity * (1.0 - 1e-9),
            root_distance_from_singularity * (1.0 + 1e-9),
            0.5 * (root_distance_from_singularity + b - 1.0),
        ):
            x = 1.0 + distance_from_singularity
            with mpmath.workdps(60):
                y = 1 + mpmath_shifted_or_stretched_position(x - 1.0, c, d, math.inf)
                expected = float(mpmath.li(y) - mpmath.li(1 + mpmath.mpf(d)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)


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
