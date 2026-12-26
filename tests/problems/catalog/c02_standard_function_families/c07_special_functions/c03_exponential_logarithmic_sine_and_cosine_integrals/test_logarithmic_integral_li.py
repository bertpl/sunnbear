"""The formula of the logarithmic integral li agrees with mpmath, also next to its root and next to the singularity."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

_FORMULA_NUMBER = (2, 7, 3, 2)


@pytest.mark.parametrize("share", [0.0, 0.25, -0.25])
def test_formula_agrees_with_mpmath(share):
    """The formula is within a relative error of 1e-13 of mpmath, at each recipe's first, middle and last tuple.

    The x-values run from the lower bound to halfway between the root and the upper bound, and the closest ones lie at
    ``10^-9`` of the root's distance from the singularity. ``c`` moves the root by `share` of its distance to the lower
    bound.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        d, d1, b = candidate.id.param_values
        c = share * (d - d1)
        # each distance is measured from the singularity at 1
        root_distance = d + c
        for distance in (
            d1,
            0.5 * (d1 + root_distance),
            root_distance * (1.0 - 1e-9),
            root_distance * (1.0 + 1e-9),
            0.5 * (root_distance + b - 1.0),
        ):
            x = 1.0 + distance
            with mpmath.workdps(60):
                y = 1 + mpmath_shifted_or_stretched_position(x - 1.0, c, d, math.inf)
                expected = float(mpmath.li(y) - mpmath.li(1 + mpmath.mpf(d)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("share", [0.0, 0.25, -0.25])
def test_formula_has_opposite_signs_at_the_floats_next_to_its_root(share):
    """Every candidate is negative at the second float below its root and positive at the second float above it, also
    where ``c`` moves the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, d1, _ = candidate.id.param_values
        c = share * (d - d1)
        root = 1.0 + (d + c)
        distance_from_root = 2.0 * math.ulp(root)
        assert candidate.xc_fun(root - distance_from_root, c) < 0.0, candidate.id
        assert candidate.xc_fun(root + distance_from_root, c) > 0.0, candidate.id
