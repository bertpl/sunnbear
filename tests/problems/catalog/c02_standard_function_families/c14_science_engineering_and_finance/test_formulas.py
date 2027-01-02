"""The specs of the shared tests name every formula of science, engineering and finance, and the van der Waals isotherm
below the critical temperature has 3 roots."""

import math

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import MPMATH_COMPARISON_SPECS
from .sign_change_specs import SIGN_CHANGE_SPECS


def test_the_specs_name_every_formula_of_the_category():
    """`MPMATH_COMPARISON_SPECS` and `SIGN_CHANGE_SPECS` each name exactly the formulas of the category "Science,
    engineering and finance"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:2] == (2, 14)
    }

    # --- assert -----------------------
    for specs in (MPMATH_COMPARISON_SPECS, SIGN_CHANGE_SPECS):
        assert {spec.formula_number for spec in specs} == formula_numbers_in_category


def test_van_der_waals_isotherm_below_the_critical_temperature_has_3_roots():
    """Every candidate of the recipe below the critical temperature changes sign at the volumes
    ``1/(1 + 2*sqrt(1 - T))``, 1 and ``1/(1 - 2*sqrt(1 - T))``, all inside the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 14, 4))
    recipe = formula.recipes()[-1]

    # --- act / assert -----------------
    for param_values in formula.build_param_tuples(recipe):
        f = formula.bind_xc_fun(param_values)
        temperature, _, a, b = param_values
        first_root = 1.0 / (1.0 + 2.0 * math.sqrt(1.0 - temperature))
        last_root = 1.0 / (1.0 - 2.0 * math.sqrt(1.0 - temperature))
        assert a < first_root < 1.0 < last_root < b, param_values
        assert f(a, 0.0) > 0.0, param_values
        assert f(0.5 * (first_root + 1.0), 0.0) < 0.0, param_values
        assert f(0.5 * (1.0 + last_root), 0.0) > 0.0, param_values
        assert f(b, 0.0) < 0.0, param_values
