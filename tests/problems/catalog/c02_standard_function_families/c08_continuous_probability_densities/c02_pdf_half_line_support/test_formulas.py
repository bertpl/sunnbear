"""Every density formula with half-line support keeps full precision next to its root ``x = r + c``, agrees with
mpmath, and stays finite at and past the support's end."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.utils.math_functions.distributions.mpmath_log_densities import MPMATH_LOG_DENSITIES

# _DISTRIBUTIONS maps each formula number to the prefix of its distribution in `MPMATH_LOG_DENSITIES`.
_DISTRIBUTIONS = {
    (2, 8, 2, 1): "gamma",
    (2, 8, 2, 2): "chi_squared",
    (2, 8, 2, 3): "log_normal",
    (2, 8, 2, 4): "weibull",
    (2, 8, 2, 5): "f_distribution",
    (2, 8, 2, 6): "inverse_gaussian",
    (2, 8, 2, 7): "inverse_gamma",
    (2, 8, 2, 8): "log_logistic",
    (2, 8, 2, 9): "chi",
    (2, 8, 2, 10): "burr_xii",
}


def test_the_distributions_name_every_formula_with_half_line_support():
    """`_DISTRIBUTIONS` names exactly the formulas of the category "PDF - half-line support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 8, 2)
    }

    # --- assert -----------------------
    assert set(_DISTRIBUTIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", _DISTRIBUTIONS)
@pytest.mark.parametrize("c", [0.05, -0.07])
def test_formula_changes_sign_beside_its_root(formula_number, c):
    """Every candidate is nonzero, with opposite signs, 2 floats either side of the float nearest its root ``r + c``,
    for ``c`` that shifts x and for ``c`` that stretches it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[-3]
        x_root = r + c
        below = candidate.xc_fun(math.nextafter(math.nextafter(x_root, -math.inf), -math.inf), c)
        above = candidate.xc_fun(math.nextafter(math.nextafter(x_root, math.inf), math.inf), c)
        assert below < 0.0 < above or above < 0.0 < below, candidate.id


@pytest.mark.parametrize("formula_number", _DISTRIBUTIONS)
@pytest.mark.parametrize("c", [0.0, 0.5, -0.5])
def test_formula_agrees_with_mpmath(formula_number, c):
    """At the first, middle and last valid tuple of each recipe, the formula is within 1e-12 of mpmath's
    ``p(y) - p(r)``, relatively, at x-values next to the root and across the interval, with ``y`` the position on the
    density's axis: ``x*r/(r + c)`` for ``c > 0``, ``x - c`` otherwise."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    log_density = MPMATH_LOG_DENSITIES[_DISTRIBUTIONS[formula_number]]

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.check_param_tuple_validity(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            candidate = formula.build_candidate(param_values)
            *shape_values, r, _, _ = param_values
            a, b = formula.interval_bounds(*param_values)
            x_root = r + c
            x_values = [a, 0.5 * (a + x_root), x_root * (1.0 - 1e-9), x_root * (1.0 + 1e-12), 0.5 * (x_root + b), b]
            for x in x_values:
                with mpmath.workdps(60):
                    if c > 0.0:
                        y = mpmath.mpf(x) * mpmath.mpf(r) / (mpmath.mpf(r) + mpmath.mpf(c))
                    else:
                        y = mpmath.mpf(x) - mpmath.mpf(c)
                    if y <= 0:
                        continue
                    log_density_at_root = log_density(mpmath.mpf(r), *shape_values)
                    # The expected value is p(r)*expm1(log p(y) - log p(r)), so that 60 digits suffice where the level
                    # is close to 1.
                    log_density_ratio = log_density(y, *shape_values) - log_density_at_root
                    expected = float(mpmath.exp(log_density_at_root) * mpmath.expm1(log_density_ratio))
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=1e-300), (candidate.id, x)


@pytest.mark.parametrize("formula_number", _DISTRIBUTIONS)
def test_formula_is_finite_at_and_past_the_support_end(formula_number):
    """At the first, middle and last candidate, ``f`` is finite and does not raise at the support's end, left of it,
    and far right of the interval, for ``c`` that shifts x and for ``c`` that stretches it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = formula.build_all_candidates()

    # --- act / assert -----------------
    for candidate in (candidates[0], candidates[len(candidates) // 2], candidates[-1]):
        for c in (-0.5, 0.0, 0.5):
            # the support's end lies at x = c for c <= 0, and stays at x = 0 for c > 0
            x_end = min(c, 0.0)
            for x in (x_end, x_end - 1.0, 1e3 * candidate.b, 1e300):
                assert math.isfinite(candidate.xc_fun(x, c)), (candidate.id, x, c)
