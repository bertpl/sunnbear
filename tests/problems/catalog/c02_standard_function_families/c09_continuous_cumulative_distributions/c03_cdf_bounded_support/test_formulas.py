"""Every CDF formula with bounded support stays finite around its interval, and has recipes that share no tuple."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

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
def test_formula_is_finite_everywhere_around_its_interval(formula_number):
    """At each fixed test problem, ``f`` is finite and does not raise at the support's ends, past them
    and far from the interval, for ``c`` that shifts and that stretches."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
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
    tuple_sets = [set(formula.build_param_tuples(recipe)) for recipe in formula.recipes()]

    # --- assert -----------------------
    assert sum(len(tuples) for tuples in tuple_sets) == len(set().union(*tuple_sets))
