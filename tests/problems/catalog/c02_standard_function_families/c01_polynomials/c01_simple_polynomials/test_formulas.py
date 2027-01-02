"""At ``c = 0``, all fixed test problems of a simple polynomial formula have the same values at the bounds of its
interval."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

# Each entry holds a simple polynomial formula's number and the bounds of its interval. At ``c = 0`` the formula is
# minus half the interval's width at the lower bound, and half the interval's width at the upper bound.
SIMPLE_POLYNOMIAL_INTERVALS = [
    pytest.param((2, 1, 1, 1), (-1.0, 1.0), id="linear_plus_even_power"),
    pytest.param((2, 1, 1, 2), (-1.0, 1.0), id="linear_plus_odd_power"),
    pytest.param((2, 1, 1, 3), (-1.0, 1.0), id="linear_plus_sum_of_even_powers"),
    pytest.param((2, 1, 1, 4), (-1.0, 1.0), id="linear_plus_sum_of_odd_powers"),
    pytest.param((2, 1, 1, 5), (0.0, 1.0), id="one_sided_linear_plus_power"),
    pytest.param((2, 1, 1, 6), (-1.0, 1.0), id="quintic"),
]


def test_the_parametrization_names_every_simple_polynomial_formula():
    """`SIMPLE_POLYNOMIAL_INTERVALS` names exactly the formulas of the category "Simple polynomials"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 1, 1)
    }

    # --- assert -----------------------
    assert {param.values[0] for param in SIMPLE_POLYNOMIAL_INTERVALS} == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, interval", SIMPLE_POLYNOMIAL_INTERVALS)
def test_every_fixed_test_problem_passes_through_the_same_points_at_the_bounds(formula_number, interval):
    """At ``c = 0`` every fixed test problem of a formula has the same values at the bounds of its interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act --------------------------
    candidates = load_fixed_test_problems(formula)

    # --- assert -----------------------
    a, b = interval
    half_width = (b - a) / 2
    for candidate in candidates:
        assert (candidate.a, candidate.b) == (a, b)
        assert candidate.xc_fun(a, 0.0) == pytest.approx(-half_width, abs=1e-12)
        assert candidate.xc_fun(b, 0.0) == pytest.approx(half_width, abs=1e-12)
