"""Every density formula with whole-line support keeps full precision next to its root ``x = r + c``, and agrees with
mpmath."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.utils.math_functions.distributions.mpmath_log_densities import MPMATH_LOG_DENSITIES

# _DISTRIBUTIONS maps each formula number to the prefix of its distribution in `MPMATH_LOG_DENSITIES`.
_DISTRIBUTIONS = {
    (2, 8, 1, 1): "normal",
    (2, 8, 1, 2): "students_t",
    (2, 8, 1, 3): "cauchy",
    (2, 8, 1, 4): "logistic",
    (2, 8, 1, 5): "laplace",
    (2, 8, 1, 6): "gumbel",
    (2, 8, 1, 7): "generalized_normal",
    (2, 8, 1, 8): "skew_normal",
    (2, 8, 1, 9): "exponentially_modified_gaussian",
    (2, 8, 1, 10): "generalized_extreme_value",
}


def test_the_distributions_name_every_formula_with_whole_line_support():
    """`_DISTRIBUTIONS` names exactly the formulas of the category "PDF - whole-line support"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:3] == (2, 8, 1)
    }

    # --- assert -----------------------
    assert set(_DISTRIBUTIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", _DISTRIBUTIONS)
@pytest.mark.parametrize("c", [0.05, -0.07])
def test_formula_changes_sign_beside_its_root(formula_number, c):
    """Every candidate is nonzero, with opposite signs, 2 floats either side of the float nearest its root ``r + c``.

    Subtracting the 2 values of the density would make the function exactly 0 on an interval of x around the root, as
    wide as about the spacing of the floats near ``r`` times ``r``'s distance from the mode.
    """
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
def test_formula_agrees_with_mpmath(formula_number):
    """At the first, middle and last valid tuple of each recipe, the formula is within 1e-12 of mpmath's
    ``p(x - c) - p(r)``, relatively, at x-values next to the root, at the mode where the interval holds it, and across
    the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    log_density = MPMATH_LOG_DENSITIES[_DISTRIBUTIONS[formula_number]]
    c = 0.0

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.check_param_tuple_validity(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            candidate = formula.build_candidate(param_values)
            *shape_values, r, _, _ = param_values
            a, b = formula.interval_bounds(*param_values)
            x_values = [a, 0.5 * (a + r), r * (1.0 - 1e-9), r * (1.0 + 1e-12), 0.5 * (r + b), b]
            if a < 0.0 < b:
                x_values.append(0.0)
            for x in x_values:
                with mpmath.workdps(60):
                    log_density_at_root = log_density(mpmath.mpf(r), *shape_values)
                    # The expected value is p(r)*expm1(log p(y) - log p(r)), so that 60 digits suffice where the level
                    # is close to 1.
                    log_density_ratio = log_density(mpmath.mpf(x) - c, *shape_values) - log_density_at_root
                    expected = float(mpmath.exp(log_density_at_root) * mpmath.expm1(log_density_ratio))
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=1e-300), (candidate.id, x)
