"""The formulas of science, engineering and finance agree with their original equations, and their values at the bounds
do not underflow."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import LOWEST_ABS_VALUE_AWAY_FROM_ROOTS
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

from .sign_change_specs import SIGN_CHANGE_SPECS, planck_x_of_maximum


# ==================================================================================================
#  The equations, in mpmath
# ==================================================================================================
def _diode_value_and_level(x, s, d, *_):
    """Return the voltage over the diode plus the one over the resistor, and the supply voltage."""
    return mpmath.exp(s * x) - 1 + x, d


def _annuity_value_and_level(x, n, r, *_):
    """Return the value of an annuity at the rates ``x`` and ``r``."""
    return tuple((1 - (1 + rate) ** (-n)) / rate if rate != 0 else n for rate in (x, r))


def _black_scholes_value_and_level(x, k, r, *_):
    """Return the price of an option at the volatilities ``x`` and ``r``."""
    return tuple(
        mpmath.ncdf(-k / s + s / 2) - mpmath.exp(k) * mpmath.ncdf(-k / s - s / 2) if s > 0 else mpmath.mpf(0)
        for s in (x, r)
    )


def _van_der_waals_value_and_level(x, temperature, d, *_):
    """Return the pressure at the volumes ``x`` and ``1 + d``."""
    return tuple(8 * temperature / (3 * v - 1) - 3 / v**2 for v in (x, 1 + d))


def _lennard_jones_value_and_level(x, p, d, *_):
    """Return the energy at the distance ``x``, and the energy level."""
    return x ** (-2 * p) - x ** (-p), d


def _kepler_value_and_level(x, q, r, *_):
    """Return ``F(x)`` and ``F(r)`` of Kepler's equation, with ``F(x) = x - (1 - q)*sin(x)``."""
    return tuple(angle - (1 - q) * mpmath.sin(angle) for angle in (x, r))


def _colebrook_value_and_level(x, eps, reynolds_number, *_):
    """Return the 2 sides of the Colebrook equation at the friction factor ``x``."""
    return 1 / mpmath.sqrt(x), -2 * mpmath.log10(eps / mpmath.mpf("3.7") + 2.51 / (reynolds_number * mpmath.sqrt(x)))


def _tan_x_equals_x_value_and_level(x, *_):
    """Return the 2 sides of ``tan(x) = x``, each times ``cos(x)``."""
    return mpmath.sin(x), x * mpmath.cos(x)


def _planck_value_and_level(x, d, *_):
    """Return Planck's law at the frequency ``x`` and at the distance ``d`` from its maximum."""
    return tuple(u**3 / mpmath.expm1(u) if u != 0 else mpmath.mpf(0) for u in (x, planck_x_of_maximum() + d))


def _morse_value_and_level(x, r, *_):
    """Return the energy at the distances ``x`` and ``r`` as ``exp(-2*u) - 2*exp(-u)``, because far out on the tail
    ``(1 - exp(-u))^2 - 1`` would be 0 in `_MPMATH_DIGITS` digits."""
    return tuple(mpmath.exp(-2 * u) - 2 * mpmath.exp(-u) for u in (x, r))


def _rachford_rice_value_and_level(x, r, k_1, k_2):
    """Return the 1st component's term of the sum, and the 2nd component's term with its sign changed."""
    share_1 = (1 + r * (k_1 - 1)) * (1 - k_2) / (k_1 - k_2)
    return share_1 * (k_1 - 1) / (1 + x * (k_1 - 1)), -(1 - share_1) * (k_2 - 1) / (1 + x * (k_2 - 1))


# ==================================================================================================
#  How c acts, in mpmath
# ==================================================================================================
def _x_and_params_at_c_0_if_c_shifts_or_stretches_x(x, c, d, *params):
    """Return the x and the parameters for Planck's law, in which a positive ``c`` stretches x about 0."""
    if c > 0:
        root = planck_x_of_maximum() + d
        return x * root / (root + c), (d, *params)
    else:
        return x - c, (d, *params)


# ==================================================================================================
#  Tests and their parametrization
# ==================================================================================================
# Each entry holds a formula's number and one of the `_..._value_and_level` helpers above. For an x and the parameters,
# the helper returns the 2 values that the formula subtracts from each other at ``c = 0``: the value at x, and the
# level.
_FORMULAS = [
    pytest.param((2, 14, 1), _diode_value_and_level, id="diode"),
    pytest.param((2, 14, 2), _annuity_value_and_level, id="annuity"),
    pytest.param((2, 14, 3), _black_scholes_value_and_level, id="black_scholes"),
    pytest.param((2, 14, 4), _van_der_waals_value_and_level, id="van_der_waals"),
    pytest.param((2, 14, 5), _lennard_jones_value_and_level, id="lennard_jones"),
    pytest.param((2, 14, 6), _kepler_value_and_level, id="kepler"),
    pytest.param((2, 14, 7), _colebrook_value_and_level, id="colebrook"),
    pytest.param((2, 14, 8), _tan_x_equals_x_value_and_level, id="tan_x_equals_x"),
    pytest.param((2, 14, 9), _planck_value_and_level, id="planck"),
    pytest.param((2, 14, 10), _morse_value_and_level, id="morse"),
    pytest.param((2, 14, 11), _rachford_rice_value_and_level, id="rachford_rice"),
]
# Each function takes an x, a ``c`` and the parameters, and returns a new x and new parameters. With those, the
# formula's equation at ``c = 0`` gives the value of f at the original x and ``c``. In the formulas that are not listed
# here, ``c`` shifts x.
_X_AND_PARAMS_AT_C_0_FUN_BY_FORMULA_NUMBER = {
    (2, 14, 5): lambda x, c, *params: (x * mpmath.exp(-c), params),  # c scales x by exp(c)
    (2, 14, 9): _x_and_params_at_c_0_if_c_shifts_or_stretches_x,
    (2, 14, 11): lambda x, c, r, *params: (x, (r + c, *params)),  # c adds to the parameter r
}
_MPMATH_DIGITS = 60
# `test_formula_agrees_with_its_equation` takes ``c`` at 0 and at this distance on both sides of 0. The distance is a
# power of 2, so that ``x - c`` is exact also at an x where the floats lie far apart.
_ABS_C = 2.0**-7
# On some intervals of the Colebrook equation, the pole lies less than `_ABS_C` below the lower bound, so
# `ColebrookEquation` takes a smaller distance.
_ABS_C_BY_FORMULA_NUMBER = {(2, 14, 7): 2.0**-21}


def test_the_parametrization_names_every_formula_of_the_category():
    """`_FORMULAS` and `SIGN_CHANGE_SPECS` each name exactly the formulas of the category "Science, engineering and
    finance"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:2] == (2, 14)
    }

    # --- assert -----------------------
    assert {param.values[0] for param in _FORMULAS} == formula_numbers_in_category
    assert {spec.formula_number for spec in SIGN_CHANGE_SPECS} == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, value_and_level_fun", _FORMULAS)
@pytest.mark.parametrize("sign_of_c", [0.0, 1.0, -1.0])
def test_formula_agrees_with_its_equation(formula_number, value_and_level_fun, sign_of_c):
    """At each recipe's first, middle and last tuple, and at x-values across the interval, the formula differs from its
    equation in mpmath by at most 1e-12 times the sum of the magnitudes of the function and its level.

    A tuple without a c-range is left out, because its function can overflow on the interval.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    c = sign_of_c * _ABS_C_BY_FORMULA_NUMBER.get(formula_number, _ABS_C)
    x_and_params_at_c_0_fun = _X_AND_PARAMS_AT_C_0_FUN_BY_FORMULA_NUMBER.get(
        formula_number, lambda x, c, *params: (x - c, params)
    )

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        if isinstance(c_range_or_rejection_reason(candidate), str):
            continue
        for share in (0.0, 0.001, 0.1, 0.5, 0.9, 1.0):
            x = candidate.a + share * (candidate.b - candidate.a)
            with mpmath.workdps(_MPMATH_DIGITS):
                x_at_c_0, params_at_c_0 = x_and_params_at_c_0_fun(*map(mpmath.mpf, (x, c, *candidate.id.param_values)))
                value, level = value_and_level_fun(x_at_c_0, *params_at_c_0)
                error = abs(mpmath.mpf(candidate.xc_fun(x, c)) - (value - level))
                assert error <= 1e-12 * (abs(value) + abs(level)), (candidate.id, x)


@pytest.mark.parametrize("formula_number", [param.values[0] for param in _FORMULAS])
def test_values_at_the_bounds_do_not_underflow(formula_number):
    """At both bounds of every candidate with a c-range, the function's magnitude is at least
    `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS`."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        if isinstance(c_range_or_rejection_reason(candidate), str):
            continue
        for x in (candidate.a, candidate.b):
            assert abs(candidate.xc_fun(x, 0.0)) >= LOWEST_ABS_VALUE_AWAY_FROM_ROOTS, (candidate.id, x)


def test_van_der_waals_isotherm_below_the_critical_temperature_has_3_roots():
    """Every candidate of the recipe below the critical temperature changes sign at the volumes
    ``1/(1 + 2*sqrt(1 - T))``, 1 and ``1/(1 - 2*sqrt(1 - T))``, all inside the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((2, 14, 4))
    recipe = formula.recipes()[-1]

    # --- act / assert -----------------
    for param_values in recipe.tuples():
        f = formula.bind_xc_fun(param_values)
        temperature, _, a, b = param_values
        first_root = 1.0 / (1.0 + 2.0 * math.sqrt(1.0 - temperature))
        last_root = 1.0 / (1.0 - 2.0 * math.sqrt(1.0 - temperature))
        assert a < first_root < 1.0 < last_root < b, param_values
        assert f(a, 0.0) > 0.0, param_values
        assert f(0.5 * (first_root + 1.0), 0.0) < 0.0, param_values
        assert f(0.5 * (1.0 + last_root), 0.0) > 0.0, param_values
        assert f(b, 0.0) < 0.0, param_values
