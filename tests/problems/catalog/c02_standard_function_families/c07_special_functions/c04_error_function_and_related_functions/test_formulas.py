"""The parameter conditions of the error function's formula and those of the functions related to it leave 1 root in the
interval."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBERS = [
    pytest.param((2, 7, 4, 1), id="fresnel_integral_c"),
    pytest.param((2, 7, 4, 2), id="fresnel_integral_s"),
    pytest.param((2, 7, 4, 3), id="imaginary_error_function"),
    pytest.param((2, 7, 4, 4), id="dawson_function"),
    pytest.param((2, 7, 4, 5), id="error_function"),
]


@pytest.mark.parametrize("formula_number", _FORMULA_NUMBERS)
def test_param_conditions_leave_1_root_in_the_interval(formula_number):
    """On a grid of parameter values, the parameter conditions accept only tuples whose formula keeps 1 sign on each
    side of the root at ``c = 0``, and accept every tuple of the formula's recipes."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    grid = [
        (r, d1, d2)
        for r in (0.0, 0.2, 0.33, 0.7, 0.95, 1.2, 1.35, 1.6, 1.7, 1.95)
        for d1 in (0.03, 0.2, 0.5, 5.0)
        for d2 in (0.03, 0.2, 0.5, 0.8, 5.0)
    ]
    recipe_combinations = [t for recipe in formula.recipes() for t in recipe.combinations()]

    # --- act --------------------------
    accepted_on_grid = [t for t in grid if formula.check_param_tuple_validity(*t)]

    # --- assert -----------------------
    assert len(accepted_on_grid) > 0
    assert all(formula.check_param_tuple_validity(*t) for t in recipe_combinations)
    for r, d1, d2 in accepted_on_grid:
        f = formula.bind_xc_fun((r, d1, d2))
        n = 400
        signs_left = {f(r - d1 * i / n, 0.0) > 0.0 for i in range(1, n + 1)}
        signs_right = {f(r + d2 * i / n, 0.0) > 0.0 for i in range(1, n + 1)}
        assert len(signs_left) == len(signs_right) == 1, (r, d1, d2)
        assert signs_left != signs_right, (r, d1, d2)
