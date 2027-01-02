"""`DISTRIBUTIONS`, from which the specs of the shared tests are built, names every density formula with bounded
support."""

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import DISTRIBUTIONS


def test_the_distributions_name_every_formula_with_bounded_support():
    """`DISTRIBUTIONS` names exactly the formulas of the category "PDF - bounded support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 8, 3)
    }

    # --- assert -----------------------
    assert set(DISTRIBUTIONS) == formula_numbers_in_category
