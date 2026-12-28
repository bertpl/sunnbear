"""The formulas of the Whittaker functions M and W agree with mpmath, change sign at their roots, and have as many roots
as their texts say."""

import math

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.core import CandidateTestProblem, FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.roots_of_candidates import floats_next_to_root, grid_steps_with_root

_WHITTAKER_FUNCTION_M_NUMBER = (2, 7, 8, 3)
_WHITTAKER_FUNCTION_W_NUMBER = (2, 7, 8, 4)

_PARAMETRIZE_FORMULAS_WITH_MPMATH_FUNCTION = pytest.mark.parametrize(
    "formula_number, mpmath_function",
    [
        pytest.param(_WHITTAKER_FUNCTION_M_NUMBER, mpmath.whitm, id="whittaker_function_m"),
        pytest.param(_WHITTAKER_FUNCTION_W_NUMBER, mpmath.whitw, id="whittaker_function_w"),
    ],
)


def _grid_that_separates_roots(candidate: CandidateTestProblem) -> np.ndarray:
    """Return 250 x-values from bound to bound that are evenly spaced in ``sqrt(x)``, as the roots nearly are."""
    return np.linspace(math.sqrt(candidate.a), math.sqrt(candidate.b), 250) ** 2


@_PARAMETRIZE_FORMULAS_WITH_MPMATH_FUNCTION
@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
def test_formula_agrees_with_mpmath(formula_number, mpmath_function, c):
    """At each recipe's first, middle and last tuple, the formula agrees with mpmath within a relative error of 1e-12,
    across the interval.

    The reference rounds ``exp(-c)`` to a float64, as the formula does. The test skips values above
    `HIGHEST_ABS_FUNCTION_VALUE`, which the formula does not reach on a c-range, and where M can be NaN.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        kappa, mu, a, b = candidate.id.param_values
        for share in (0.0, 1e-6, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0):
            x = a + share * (b - a)
            with mpmath.workdps(40):
                expected = float(mpmath_function(kappa, mu, mpmath.mpf(x) * math.exp(-c)))
            if abs(expected) <= HIGHEST_ABS_FUNCTION_VALUE:
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


@_PARAMETRIZE_FORMULAS_WITH_MPMATH_FUNCTION
def test_formula_changes_sign_at_the_floats_next_to_a_root(formula_number, mpmath_function):
    """At each recipe's first, middle and last tuple, the formula has the sign of mpmath's function at the 2 floats next
    to the leftmost, the middle and the rightmost root, or is 0 where a float is the exact root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        kappa, mu, _, _ = candidate.id.param_values
        steps = grid_steps_with_root(candidate, _grid_that_separates_roots(candidate), c=0.0)
        assert steps, candidate.id
        for step in (steps[0], steps[len(steps) // 2], steps[-1]):
            for x in floats_next_to_root(candidate, *step, c=0.0):
                with mpmath.workdps(40):
                    expected = mpmath_function(kappa, mu, mpmath.mpf(x))
                assert np.sign(candidate.xc_fun(x, 0.0)) == mpmath.sign(expected), (candidate.id, x)


@pytest.mark.parametrize("formula_number", [_WHITTAKER_FUNCTION_M_NUMBER, _WHITTAKER_FUNCTION_W_NUMBER])
@pytest.mark.parametrize("kappa, mu", [(1.7, 0.0), (2.0, 0.5), (5.25, 1.5), (13.5, 3.0), (24.9, 0.25), (30.0, 10.0)])
def test_number_of_roots(formula_number, kappa, mu):
    """Both functions have ``kappa - mu - 1/2`` roots above 0, rounded up to an integer."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate((kappa, mu, 1e-6, 500.0))

    # --- act --------------------------
    steps = grid_steps_with_root(candidate, _grid_that_separates_roots(candidate), c=0.0)

    # --- assert -----------------------
    assert len(steps) == math.ceil(kappa - mu - 0.5)
