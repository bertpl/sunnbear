"""The formulas of the complete elliptic integrals agree with mpmath and keep their precision next to their root."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

# Each entry holds the number of a formula ``F(y) - F(1 - d)``, and ``F`` as computed with mpmath.
_FORMULAS = [
    pytest.param((2, 7, 7, 3), mpmath.ellipk, id="1st-kind"),
    pytest.param((2, 7, 7, 4), mpmath.ellipe, id="2nd-kind"),
]
# Each entry is a value of c as a fraction of d, the distance from the root to 1: c is 0, shifts x, or stretches it.
_FRACTIONS_OF_D = [0.0, 0.25, -0.25]


def _mpmath_formula_value(mpmath_function, x: float, c: float, d: float) -> mpmath.mpf:
    """Return ``F(y) - F(1 - d)`` as mpmath computes it.

    ``1 - y`` is ``1 - x``, shifted by ``-c`` or stretched about 0.
    """
    with mpmath.workdps(60):
        m1 = mpmath_shifted_or_stretched_position(1 - mpmath.mpf(x), -c, d, math.inf)
        return mpmath_function(1 - m1) - mpmath_function(1 - mpmath.mpf(d))


@pytest.mark.parametrize("formula_number, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("fraction_of_d", _FRACTIONS_OF_D)
def test_formula_agrees_with_mpmath_across_its_interval(formula_number, mpmath_function, fraction_of_d):
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, at the bounds
    and halfway between each of them and the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        d = candidate.id.param_values[0]
        c = fraction_of_d * d
        root = 1.0 - d + c
        for x in (candidate.a, 0.5 * (candidate.a + root), 0.5 * (root + candidate.b), candidate.b):
            expected = float(_mpmath_formula_value(mpmath_function, x, c, d))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("formula_number, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("fraction_of_d", _FRACTIONS_OF_D)
def test_formula_keeps_full_precision_next_to_its_root(formula_number, mpmath_function, fraction_of_d):
    """Every candidate is within 1e-13 of mpmath, relatively, at floats next to its root and at ``1e-9*d`` right of it.

    Left of ``x = 1/2``, ``1 - x`` is rarely a float, so a formula that rounds it would lose this precision.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d = candidate.id.param_values[0]
        c = fraction_of_d * d
        root = 1.0 - d + c
        for x in (root - 2.0 * math.ulp(root), root - math.ulp(root), root + math.ulp(root), root + 1e-9 * d):
            expected = float(_mpmath_formula_value(mpmath_function, x, c, d))
            assert expected != 0.0
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)
