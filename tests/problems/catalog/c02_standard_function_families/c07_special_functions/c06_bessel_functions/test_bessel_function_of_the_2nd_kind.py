"""The formula of the Bessel function of the 2nd kind agrees with mpmath, and its interval holds ``2*n - 1`` zeros of
``Y_nu``."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

_FORMULA_NUMBER = (2, 7, 6, 2)


@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
def test_formula_agrees_with_mpmath(c):
    """At each recipe's first, middle and last tuple, the formula agrees with mpmath to a relative error of 1e-14, plus
    the effect of a relative error of 1e-15 in the scaled x, ``x*exp(-c/n)``.

    That effect covers the rounding of the scaled x to a float64, which changes the phase of ``Y_nu`` noticeably for a
    large x.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        nu, n, _ = candidate.id.param_values
        for share in (0.0, 0.001, 0.1, 0.5, 0.9, 1.0):
            x = candidate.a + share * (candidate.b - candidate.a)
            with mpmath.workdps(60):
                scaled_x = mpmath.mpf(x) * mpmath.exp(-mpmath.mpf(c) / n)
                expected = mpmath.bessely(nu, scaled_x)
                slope = abs(mpmath.bessely(nu, scaled_x, derivative=1))
                error = abs(mpmath.mpf(candidate.xc_fun(x, c)) - expected)
                assert error <= 1e-15 * scaled_x * slope + 1e-14 * abs(expected), (candidate.id, x)


@pytest.mark.parametrize("nu", [0.0, 0.5, 7.5, 20.0])
@pytest.mark.parametrize("n", [1, 2, 8])
def test_interval_holds_2n_minus_1_zeros(nu, n):
    """The upper bound lies halfway between zero number ``2*n - 1`` and zero number ``2*n`` of ``Y_nu``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act --------------------------
    _, b = formula.interval_bounds(nu, float(n), 0.25)

    # --- assert -----------------------
    expected = (mpmath.besselyzero(nu, 2 * n - 1) + mpmath.besselyzero(nu, 2 * n)) / 2
    assert b == pytest.approx(float(expected), rel=1e-14)
