"""Every density formula with bounded support stays finite at and past the ends of its support."""

import math

import pytest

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
            for x in (0.0, c, a, b, 1.0, a - 1.0, b + 1.0, 1e3 * (b + 1.0), -1e300, 1e300):
                assert math.isfinite(candidate.xc_fun(x, c)), (candidate.id, x, c)
