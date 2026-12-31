"""These tests cover these properties of the CDF formulas with bounded support:

- the full precision of every formula next to its root ``x = r + c``;
- the finite values around the interval;
- the recipes, which share no tuple.
"""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import DISTRIBUTIONS


def test_the_distributions_name_every_formula_with_bounded_support():
    """`DISTRIBUTIONS` names exactly the formulas of the category "CDF - bounded support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 9, 3)
    }

    # --- assert -----------------------
    assert set(DISTRIBUTIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", DISTRIBUTIONS)
@pytest.mark.parametrize("c", [0.05, -0.07])
def test_formula_changes_sign_beside_its_root(formula_number, c):
    """Every candidate is nonzero, with opposite signs, 2 floats either side of the float nearest its root ``r + c``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[-3]
        x_root = r + c
        below = candidate.xc_fun(math.nextafter(math.nextafter(x_root, -math.inf), -math.inf), c)
        above = candidate.xc_fun(math.nextafter(math.nextafter(x_root, math.inf), math.inf), c)
        assert below < 0.0 < above, candidate.id


@pytest.mark.parametrize("formula_number", DISTRIBUTIONS)
def test_formula_is_finite_everywhere_around_its_interval(formula_number):
    """At the first, middle and last candidate, ``f`` is finite and does not raise at the support's ends, past them
    and far from the interval, for ``c`` that shifts and that stretches."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = formula.build_all_candidates()

    # --- act / assert -----------------
    for candidate in (candidates[0], candidates[len(candidates) // 2], candidates[-1]):
        a, b = candidate.a, candidate.b
        for c in (-0.5 * (b - a), 0.0, 0.5 * (b - a)):
            for x in (0.0, c, a, b, math.pi, -math.pi, a - 1.0, b + 1.0, 1e3 * (b + 1.0), -1e300, 1e300):
                assert math.isfinite(candidate.xc_fun(x, c)), (candidate.id, x, c)


@pytest.mark.parametrize("formula_number", DISTRIBUTIONS)
def test_recipes_share_no_tuple(formula_number):
    """No 2 recipes of a formula hold the same tuple, so each test problem comes from 1 kind of recipe."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    tuple_sets = [set(recipe.tuples()) for recipe in formula.recipes()]

    # --- assert -----------------------
    assert sum(len(tuples) for tuples in tuple_sets) == len(set().union(*tuple_sets))
