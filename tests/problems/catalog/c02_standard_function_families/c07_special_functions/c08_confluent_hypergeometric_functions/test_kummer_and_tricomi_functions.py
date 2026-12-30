"""The formulas of Kummer's function M and Tricomi's function U agree with mpmath, change sign at the floats next to a
root, and M has as many roots as the formula's texts say."""

import math

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.roots_of_candidates import floats_next_to_root, grid_steps_with_root

_KUMMER_FUNCTION_M_NUMBER = (2, 7, 8, 1)
_TRICOMI_FUNCTION_U_NUMBER = (2, 7, 8, 2)


# ==================================================================================================
#  Agreement with mpmath
# ==================================================================================================
def _kummer_function_m_reference(
    x: float, c: float, alpha: float, beta: float, d: float, _a: float, _b: float
) -> mpmath.mpf:
    """Return ``M(alpha, beta, x - c) - d``.

    An ``alpha`` of -2^-500 changes the value of ``M`` from the 151st digit on, and mpmath loses that change at 60
    digits, so the reference takes 260.
    """
    with mpmath.workdps(260):
        return mpmath.hyp1f1(alpha, beta, mpmath.mpf(x) - c) - d


def _tricomi_function_u_reference(
    x: float, c: float, alpha: float, beta: float, r: float, _a: float, _b: float
) -> mpmath.mpf:
    """Return ``U(alpha, beta, x*exp(-c)) - U(alpha, beta, r)``, with ``exp(-c)`` rounded to a float64 as in the
    formula."""
    with mpmath.workdps(60):
        u = mpmath.mpf(x) * math.exp(-c)
        return mpmath.hyperu(alpha, beta, u) - mpmath.hyperu(alpha, beta, r)


_FORMULAS_WITH_REFERENCE = [
    pytest.param(_KUMMER_FUNCTION_M_NUMBER, _kummer_function_m_reference, id="kummer_function_m"),
    pytest.param(_TRICOMI_FUNCTION_U_NUMBER, _tricomi_function_u_reference, id="tricomi_function_u"),
]


@pytest.mark.parametrize("c", [0.0, 0.1, -0.1])
@pytest.mark.parametrize("formula_number, reference", _FORMULAS_WITH_REFERENCE)
def test_formula_agrees_with_mpmath(formula_number, reference, c):
    """At each recipe's first, middle and last tuple, the formula agrees with mpmath within a relative error of 1e-13,
    across the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        for share in (0.0, 1e-6, 0.03, 0.5, 0.96, 1.0):
            x = a + share * (b - a)
            expected = float(reference(x, c, *candidate.id.param_values))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)


# ==================================================================================================
#  Roots
# ==================================================================================================
@pytest.mark.parametrize("c", [0.0, 2.0**-30])
@pytest.mark.parametrize("formula_number, reference", _FORMULAS_WITH_REFERENCE)
def test_formula_agrees_with_mpmath_at_the_floats_next_to_a_root(formula_number, reference, c):
    """At each recipe's first, middle and last tuple, the formula agrees with mpmath at the 2 floats next to a root:
    within 1% of the value, or, where a float lies extremely close to the root, within 1% of the difference between
    the function's values at that float and at the next one. So the formula has the right sign there, or is 0 where a
    float is the exact root.

    There, the difference of the function and its level is about as small as the rounding error of a float64, so a
    difference of 2 float64 values could be 0 or have the wrong sign.

    ``M`` equals a level of 1 at ``x = 0``. The value at the float next to that root is subnormal, so it can be off by 1
    unit in the last place.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        for x in floats_next_to_root(candidate, candidate.a, candidate.b, c=c):
            expected = float(reference(x, c, *candidate.id.param_values))
            change_to_next_float = (
                float(reference(math.nextafter(x, math.inf), c, *candidate.id.param_values)) - expected
            )
            abs_tolerance = max(0.01 * abs(change_to_next_float), math.ulp(0.0))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=0.01, abs=abs_tolerance), (candidate.id, x)


@pytest.mark.parametrize(
    "alpha, beta, n_roots_on_left, n_roots_on_right",
    [
        (-0.5, 1.0, 0, 1),
        (-3.2, 7.0, 0, 4),
        (-24.9, 0.25, 0, 25),
        (-24.9, 10.0, 0, 25),
        (-29.9, 20.0, 0, 30),
        (0.5, 1.0, 0, 0),
        (3.3, 3.2, 1, 0),
        (18.0, 5.0, 13, 0),
        (19.0, 0.25, 19, 0),
        (30.0, 0.25, 30, 0),
    ],
)
def test_number_of_roots_of_kummer_function_m(alpha, beta, n_roots_on_left, n_roots_on_right):
    """``M`` has ``-alpha`` roots at a positive x for ``alpha < 0``, and ``alpha - beta`` roots at a negative x for
    ``alpha > beta``, both rounded up to an integer, and no other roots."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_KUMMER_FUNCTION_M_NUMBER)
    candidate = formula.build_candidate((alpha, beta, 0.0, -1.0, 1.0))
    # |x| is below 144 at every root, and the roots are about evenly spaced in sqrt(|x|), more than 0.1 apart
    distances_from_0 = np.linspace(0.0, 12.0, 121) ** 2

    # --- act --------------------------
    steps_on_left = grid_steps_with_root(candidate, -distances_from_0, c=0.0)
    steps_on_right = grid_steps_with_root(candidate, distances_from_0, c=0.0)

    # --- assert -----------------------
    assert len(steps_on_left) == n_roots_on_left
    assert len(steps_on_right) == n_roots_on_right
