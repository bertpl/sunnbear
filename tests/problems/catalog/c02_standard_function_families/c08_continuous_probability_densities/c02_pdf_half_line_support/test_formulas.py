"""`DISTRIBUTIONS`, from which the specs of the shared tests are built, names every density formula with half-line
support."""

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import DISTRIBUTIONS


def test_the_distributions_name_every_formula_with_half_line_support():
    """`DISTRIBUTIONS` names exactly the formulas of the category "PDF - half-line support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 8, 2)
    }

    # --- assert -----------------------
    assert set(DISTRIBUTIONS) == formula_numbers_in_category
