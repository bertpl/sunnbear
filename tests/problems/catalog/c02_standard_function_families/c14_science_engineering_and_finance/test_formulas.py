"""The formulas of science, engineering and finance agree with their original equations and keep their precision next to
their roots."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.problems.presentation import ScalesX
from tests.problems.helpers.presentations import presentation_of_shipped_formula
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe


# ==================================================================================================
#  The equations and their roots, in mpmath
# ==================================================================================================
def _diode_value_and_level(x, s, d, *_):
    """Return the voltage over the diode plus the one over the resistor, and the supply voltage."""
    return mpmath.exp(s * x) - 1 + x, d


def _diode_root(s, d, *_):
    """Return the voltage over the diode, from the principal branch of the Lambert W function."""
    return 1 + d - mpmath.lambertw(s * mpmath.exp(s * (1 + d))).real / s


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


def _lennard_jones_root(p, d, *_):
    """Return the distance on the wall for a level of at least 0, and the one on the tail for a level below 0."""
    if d >= 0:
        y = (1 + mpmath.sqrt(1 + 4 * d)) / 2
    else:
        y = (1 - mpmath.sqrt(1 + 4 * d)) / 2
    return y ** (-1 / p)


def _kepler_value_and_level(x, q, r, *_):
    """Return ``F(x)`` and ``F(r)`` of Kepler's equation, with ``F(x) = x - (1 - q)*sin(x)``."""
    return tuple(angle - (1 - q) * mpmath.sin(angle) for angle in (x, r))


# Each entry holds a formula's number and 2 functions. The 1st returns the value of the formula's function and the level
# that the formula subtracts from it, for the shifted or scaled x and the parameters. The 2nd returns the root at
# ``c = 0`` for the parameters.
_FORMULAS = [
    pytest.param((2, 14, 1), _diode_value_and_level, _diode_root, id="diode"),
    pytest.param((2, 14, 2), _annuity_value_and_level, lambda n, r, b: r, id="annuity"),
    pytest.param((2, 14, 3), _black_scholes_value_and_level, lambda k, r, b: r, id="black_scholes"),
    pytest.param((2, 14, 4), _van_der_waals_value_and_level, lambda temperature, d, a, b: 1 + d, id="van_der_waals"),
    pytest.param((2, 14, 5), _lennard_jones_value_and_level, _lennard_jones_root, id="lennard_jones"),
    pytest.param((2, 14, 6), _kepler_value_and_level, lambda q, r, d1, d2: r, id="kepler"),
]
_MPMATH_DIGITS = 60
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the test evaluates the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_OVER_INTERVAL_WIDTH = -44


def test_the_parametrization_names_every_formula_of_the_category():
    """`_FORMULAS` names exactly the formulas of the category "Science, engineering and finance"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:2] == (2, 14)
    }

    # --- assert -----------------------
    assert {param.values[0] for param in _FORMULAS} == formula_numbers_in_category


@pytest.mark.parametrize("formula_number, value_and_level_fun, root_at_c_0_fun", _FORMULAS)
def test_formula_changes_sign_next_to_its_root(formula_number, value_and_level_fun, root_at_c_0_fun):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate is nonzero, with opposite signs.

    A formula that computes the difference of 2 values is exactly 0 on a band around its root, and this test shows that
    the band is far narrower than the accuracy to which a solver finds the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        with mpmath.workdps(_MPMATH_DIGITS):
            root = float(root_at_c_0_fun(*map(mpmath.mpf, candidate.id.param_values)))
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_OVER_INTERVAL_WIDTH
        signs = {math.copysign(1.0, candidate.xc_fun(x, 0.0)) for x in (root - distance, root + distance)}
        assert signs == {-1.0, 1.0}, candidate.id
        assert candidate.xc_fun(root - distance, 0.0) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, 0.0) != 0.0, candidate.id


@pytest.mark.parametrize("formula_number, value_and_level_fun, root_at_c_0_fun", _FORMULAS)
@pytest.mark.parametrize("c", [0.0, 0.01, -0.01])
def test_formula_agrees_with_its_equation(formula_number, value_and_level_fun, root_at_c_0_fun, c):
    """At each recipe's first, middle and last tuple, and at x-values across the interval, the formula differs from its
    equation in mpmath by at most 1e-12 times the sum of the magnitudes of the function and its level."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        for share in (0.0, 0.001, 0.1, 0.5, 0.9, 1.0):
            x = candidate.a + share * (candidate.b - candidate.a)
            with mpmath.workdps(_MPMATH_DIGITS):
                if isinstance(presentation_of_shipped_formula(formula).effect_of_c, ScalesX):
                    x_at_c_0 = mpmath.mpf(x) * mpmath.exp(-mpmath.mpf(c))
                else:
                    x_at_c_0 = mpmath.mpf(x) - mpmath.mpf(c)
                value, level = value_and_level_fun(x_at_c_0, *map(mpmath.mpf, candidate.id.param_values))
                error = abs(mpmath.mpf(candidate.xc_fun(x, c)) - (value - level))
                assert error <= 1e-12 * (abs(value) + abs(level)), (candidate.id, x)


@pytest.mark.parametrize("formula_number", [param.values[0] for param in _FORMULAS])
def test_values_at_the_bounds_neither_overflow_nor_have_a_square_that_underflows(formula_number):
    """At both bounds of every candidate, the function's magnitude is at least 1e-150, whose square float64 still holds,
    and at most about 1e300."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        for x in (candidate.a, candidate.b):
            assert 1e-150 <= abs(candidate.xc_fun(x, 0.0)) <= 1.01e300, (candidate.id, x)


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
