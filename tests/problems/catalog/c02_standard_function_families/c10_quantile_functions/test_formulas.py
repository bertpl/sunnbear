"""The formulas of the quantile functions accept only parameter tuples with a sign change in the interval."""

import itertools
import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import MPMATH_QUANTILE_FUNCTIONS


def test_the_mpmath_quantile_functions_name_every_quantile_function_formula():
    """`MPMATH_QUANTILE_FUNCTIONS` names exactly the formulas of the category "Quantile functions"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:2] == (2, 10)
    }

    # --- assert -----------------------
    assert set(MPMATH_QUANTILE_FUNCTIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", MPMATH_QUANTILE_FUNCTIONS)
def test_param_conditions_accept_only_finite_values_of_opposite_sign_at_the_bounds(formula_number):
    """On a grid of parameter values, which holds distances of 0 and distances that sum to 1 or more, the parameter
    conditions accept only tuples whose values at the 2 bounds are finite and, at ``c = 0``, of opposite sign."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    distances = [0.0, 2.0**-60, 2.0**-53, 2.0**-20, 0.25, 0.5, 0.75]
    if "lambda_" in formula.param_names:
        shape_param_tuples = [(lambda_,) for lambda_ in (-3.0, -0.1, 0.0, 0.1, 1.0, 1.5, 2.0, 100.0)]
    elif "xi" in formula.param_names:
        shape_param_tuples = [(xi,) for xi in (-10.0, -0.01, 0.0, 0.1, 3.0)]
    else:
        shape_param_tuples = [()]
    grid = [
        (*shape_params, d1, d2) for shape_params, d1, d2 in itertools.product(shape_param_tuples, distances, distances)
    ]

    # --- act --------------------------
    accepted_on_grid = [t for t in grid if formula.check_param_tuple_validity(*t)]

    # --- assert -----------------------
    assert 0 < len(accepted_on_grid) < len(grid)
    for param_values in accepted_on_grid:
        f = formula.bind_xc_fun(param_values)
        a, b = formula.interval_bounds(*param_values)
        assert -math.inf < f(a, 0.0) < 0.0 < f(b, 0.0) < math.inf, param_values
