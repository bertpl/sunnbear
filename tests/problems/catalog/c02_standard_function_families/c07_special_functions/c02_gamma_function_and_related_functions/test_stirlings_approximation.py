"""The formula of Stirling's approximation agrees with mpmath, also next to its root, and its values stay
small enough to be squared."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

_FORMULA_NUMBER = (2, 7, 2, 2)


def _mpmath_stirlings_approximation(y: mpmath.mpf) -> mpmath.mpf:
    """Return ``sqrt(2*pi*y)*(y/e)^y``."""
    return mpmath.sqrt(2 * mpmath.pi * y) * (y / mpmath.e) ** y


@pytest.mark.parametrize("c", [0.0, 2.0**-22, -(2.0**-22)])
def test_formula_agrees_with_mpmath(c):
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, at x-values
    from the bounds to a relative distance of ``10^-9`` from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        r, b = candidate.id.param_values
        root = r + c
        for x in (0.0, 0.5 * root, root * (1.0 - 1e-9), root * (1.0 + 1e-9), 0.5 * (root + b), b):
            with mpmath.workdps(60):
                y = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
                expected = float(_mpmath_stirlings_approximation(y) - _mpmath_stirlings_approximation(mpmath.mpf(r)))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12), (candidate.id, x)


def test_formula_has_opposite_signs_at_the_floats_next_to_its_root():
    """At ``c = 0``, every candidate is 0 at its root, negative at the float below it and positive at the one above."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r, _ = candidate.id.param_values
        assert candidate.xc_fun(r, 0.0) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(r, 0.0), 0.0) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(r, math.inf), 0.0) > 0.0, candidate.id


def test_square_of_the_highest_value_stays_finite():
    """Every candidate's highest value, at the upper bound and the lowest possible ``c``, is at most
    `HIGHEST_ABS_FUNCTION_VALUE`, so that a solver can square it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r, b = candidate.id.param_values
        assert candidate.xc_fun(b, -r) <= HIGHEST_ABS_FUNCTION_VALUE, candidate.id
