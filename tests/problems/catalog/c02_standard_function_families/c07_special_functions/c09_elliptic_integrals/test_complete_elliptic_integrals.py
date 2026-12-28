"""The formulas of the complete elliptic integrals agree with mpmath and keep their precision next to their root."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


def _complete_integral_third_kind(m: mpmath.mpf, params: dict[str, float]) -> mpmath.mpf:
    """Return the complete elliptic integral of the 3rd kind as mpmath computes it."""
    return mpmath.ellippi(1 - mpmath.mpf(params["n1"]), m)


# Each entry holds the number of a formula ``F(y) - F(1 - d)``, and ``F(m)`` for the formula's parameters as computed
# with mpmath.
_FORMULAS = [
    pytest.param((2, 7, 9, 3), lambda m, params: mpmath.ellipk(m), id="1st-kind"),
    pytest.param((2, 7, 9, 4), lambda m, params: mpmath.ellipe(m), id="2nd-kind"),
    pytest.param((2, 7, 9, 6), _complete_integral_third_kind, id="3rd-kind"),
]
# Each entry is a value of c as a fraction of d, the distance from the root to 1: c is 0, shifts x, or stretches it.
_FRACTIONS_OF_D = [0.0, 0.25, -0.25]
# mpmath computes the integral of the 3rd kind slowly, so 1 test evaluates only 1 in this many candidates of its
# formula.
_CANDIDATE_STEP_THIRD_KIND = 5


def _mpmath_formula_value(mpmath_function, x: float, c: float, params: dict[str, float]) -> mpmath.mpf:
    """Return ``F(y) - F(1 - d)`` as mpmath computes it.

    ``1 - y`` is ``1 - x``, shifted by ``-c`` or stretched about 0.
    """
    with mpmath.workdps(60):
        m1 = mpmath_shifted_or_stretched_position(1 - mpmath.mpf(x), -c, params["d"], math.inf)
        return mpmath_function(1 - m1, params) - mpmath_function(1 - mpmath.mpf(params["d"]), params)


@pytest.mark.parametrize("formula_number, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("fraction_of_d", _FRACTIONS_OF_D)
def test_formula_agrees_with_mpmath_across_its_interval(formula_number, mpmath_function, fraction_of_d):
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, at the bounds
    and halfway between each of them and the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        params = dict(zip(formula.param_names, candidate.id.param_values, strict=True))
        d = params["d"]
        c = fraction_of_d * d
        root = 1.0 - d + c
        for x in (candidate.a, 0.5 * (candidate.a + root), 0.5 * (root + candidate.b), candidate.b):
            expected = float(_mpmath_formula_value(mpmath_function, x, c, params))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("formula_number, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("fraction_of_d", _FRACTIONS_OF_D)
def test_formula_keeps_full_precision_next_to_its_root(formula_number, mpmath_function, fraction_of_d):
    """Candidates are within 1e-13 of mpmath, relatively, at floats next to their root and at ``1e-9*d`` right of it.

    Left of ``x = 1/2``, ``1 - x`` is rarely a float, so a formula that rounds it would lose this precision. For a root
    at 0, the floats next to it are subnormal, so the test takes the spacing of the floats at ``d`` there.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    candidates = formula.build_all_candidates()
    if mpmath_function is _complete_integral_third_kind:
        candidates = candidates[::_CANDIDATE_STEP_THIRD_KIND]

    # --- act / assert -----------------
    for candidate in candidates:
        params = dict(zip(formula.param_names, candidate.id.param_values, strict=True))
        d = params["d"]
        c = fraction_of_d * d
        root = 1.0 - d + c
        if root == 0.0:
            spacing = math.ulp(d)
        else:
            spacing = math.ulp(root)
        for x in (root - 2.0 * spacing, root - spacing, root + spacing, root + 1e-9 * d):
            expected = float(_mpmath_formula_value(mpmath_function, x, c, params))
            assert expected != 0.0
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)
