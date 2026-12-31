"""The data for the comparison with mpmath and for the check of the sign next to the root covers every density formula
with whole-line support."""

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import DISTRIBUTIONS


def test_the_distributions_name_every_formula_with_whole_line_support():
    """`DISTRIBUTIONS` names exactly the formulas of the category "PDF - whole-line support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 8, 1)
    }

    # --- assert -----------------------
    assert set(DISTRIBUTIONS) == formula_numbers_in_category
