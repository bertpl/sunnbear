"""The polylogarithm's formula changes its sign at its root, and stays finite up to the upper bound."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 10, 2)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width. The test evaluates the formula closer to the
# root than that, at 2^-44 of the interval's width.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
def test_formula_changes_sign_at_its_root(c):
    """Every candidate is negative just left of its root at ``x = c``, and positive just right of it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        assert candidate.xc_fun(c - distance, c) < 0.0 < candidate.xc_fun(c + distance, c), candidate.id


@pytest.mark.parametrize("c", [-0.25, 0.0, 0.25])
def test_formula_is_finite_up_to_the_upper_bound(c):
    """Every candidate is positive and finite at its upper bound and at the float below it, for every sign of ``c``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        for x in (math.nextafter(candidate.b, -math.inf), candidate.b):
            assert 0.0 < candidate.xc_fun(x, c) < math.inf, candidate.id
