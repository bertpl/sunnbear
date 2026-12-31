"""The formula of the Hardy Z function changes its sign within 100 floats of a root, and ``c`` shifts its curve."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 13, 6)


@pytest.mark.parametrize("root", [0.0628661749205813, 0.1005646726467215])
def test_formula_changes_sign_within_100_floats_of_a_root(root):
    """Next to the 2 roots near ``t = 7005``, f has opposite signs 100 floats of x left and right of the root, although
    65536 floats of x lie between 2 floats of ``t0 + x``."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_FORMULA_NUMBER).build_candidate((7005.0, 0.0, 0.08, 0.0))
    distance = 100.0 * math.ulp(root)

    # --- act --------------------------
    value_left_of_root = candidate.xc_fun(root - distance, 0.0)
    value_right_of_root = candidate.xc_fun(root + distance, 0.0)

    # --- assert -----------------------
    assert value_left_of_root * value_right_of_root < 0.0


@pytest.mark.parametrize("t0", [0.0, 7005.0])
def test_c_moves_the_curve_by_c(t0):
    """``f(x + c, c)`` equals ``f(x, 0)``, for an ``x + c`` that float64 holds exactly."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_FORMULA_NUMBER).build_candidate((t0, 0.0, 20.0, 0.25))

    # --- act / assert -----------------
    for x in (0.5, 3.25, 15.0):
        assert candidate.xc_fun(x + 0.125, 0.125) == candidate.xc_fun(x, 0.0)
