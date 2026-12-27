"""The formula of the exponential integral E_n agrees with mpmath, and changes sign at its root."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

_FORMULA_NUMBER = (2, 7, 3, 5)


@pytest.mark.parametrize("c_over_r", [0.0, 0.25, -0.25])
def test_formula_agrees_with_mpmath(c_over_r):
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, at x-values
    from the bounds to a relative distance of ``10^-9`` from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        n, r, _, _ = candidate.id.param_values
        c = c_over_r * r
        root = r + c
        for x in (a, 0.5 * (a + root), root * (1.0 - 1e-9), root * (1.0 + 1e-9), 0.5 * (root + b), b):
            with mpmath.workdps(100):
                y = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
                if y == 0:
                    value_at_y = mpmath.mpf(1) / (n - 1)
                else:
                    value_at_y = mpmath.expint(int(n), y)
                expected = float(value_at_y - mpmath.expint(int(n), mpmath.mpf(r)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("c_over_r", [0.0, 0.25, -0.25])
def test_formula_changes_sign_next_to_its_root(c_over_r):
    """Every candidate is positive 2 ulps below its root and negative 2 ulps above it, also where ``c`` moves the
    root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[1]
        c = c_over_r * r
        root = r + c
        distance = 2.0 * math.ulp(root)
        assert candidate.xc_fun(root - distance, c) > 0.0 > candidate.xc_fun(root + distance, c), candidate.id
