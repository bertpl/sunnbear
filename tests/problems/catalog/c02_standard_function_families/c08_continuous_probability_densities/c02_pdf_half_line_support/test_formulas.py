"""Every density formula with half-line support stays finite at and past the support's end."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

from .mpmath_comparison_specs import DISTRIBUTIONS


def test_the_distributions_name_every_formula_with_half_line_support():
    """`DISTRIBUTIONS` names exactly the formulas of the category "PDF - half-line support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 8, 2)
    }

    # --- assert -----------------------
    assert set(DISTRIBUTIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", DISTRIBUTIONS)
def test_formula_is_finite_at_and_past_the_support_end(formula_number):
    """At each fixed test problem, ``f`` is finite and does not raise at the support's end, left of it,
    and far right of the interval, for ``c`` that shifts x and for ``c`` that stretches it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        for c in (-0.5, 0.0, 0.5):
            # the support's end lies at x = c for c <= 0, and stays at x = 0 for c > 0
            x_end = min(c, 0.0)
            for x in (x_end, x_end - 1.0, 1e3 * candidate.b, 1e300):
                assert math.isfinite(candidate.xc_fun(x, c)), (candidate.id, x, c)
