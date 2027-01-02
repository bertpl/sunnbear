"""`DISTRIBUTIONS` names every CDF formula with bounded support, and no 2 recipes of the same formula share a tuple."""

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
def test_recipes_share_no_tuple(formula_number):
    """No 2 recipes of a formula hold the same tuple, so each test problem comes from 1 kind of recipe."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    tuple_sets = [set(formula.build_param_tuples(recipe)) for recipe in formula.recipes()]

    # --- assert -----------------------
    assert sum(len(tuples) for tuples in tuple_sets) == len(set().union(*tuple_sets))
