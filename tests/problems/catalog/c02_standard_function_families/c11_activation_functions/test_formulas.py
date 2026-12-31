"""These tests cover these properties of the activation function formulas:

- the agreement of `LogisticSigmoid` with mpmath;
- the ratio of the 2 slopes of `LeakyReLU`;
- the flat part of `ReLU`.
"""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

from .mpmath_comparison_specs import MPMATH_ACTIVATIONS
from .sign_change_specs import SIGN_CHANGE_SPECS

_LEAKY_RELU_NUMBER = (2, 11, 7)
_LOGISTIC_SIGMOID_NUMBER = (2, 11, 8)
_RELU_NUMBER = (2, 11, 9)


def test_the_tested_formulas_are_exactly_the_activation_function_formulas():
    """`MPMATH_ACTIVATIONS`, `_LEAKY_RELU_NUMBER`, `_LOGISTIC_SIGMOID_NUMBER` and `_RELU_NUMBER` name exactly the
    formulas of the category "Activation functions", and `SIGN_CHANGE_SPECS` names the same formulas."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:2] == (2, 11)
    }

    # --- assert -----------------------
    assert {
        *MPMATH_ACTIVATIONS,
        _LEAKY_RELU_NUMBER,
        _LOGISTIC_SIGMOID_NUMBER,
        _RELU_NUMBER,
    } == formula_numbers_in_category
    assert {spec.formula_number for spec in SIGN_CHANGE_SPECS} == formula_numbers_in_category


@pytest.mark.parametrize("r", [0.0, -2.0, -20.0, -256.0])
def test_logistic_sigmoid_agrees_with_mpmath(r):
    """`LogisticSigmoid` is within 1e-13 of mpmath, relatively, from next to its root to 2^40 away on both sides.

    The values of ``r`` include the ends of each recipe's range, and 2^40 is the recipes' largest distance from the root
    to a bound.
    """
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(_LOGISTIC_SIGMOID_NUMBER).build_candidate((r, 2.0**40, 2.0**40))
    c = 0.05

    # --- act / assert -----------------
    for distance in (1e-12, 1e-6, 0.25, 0.99, 1.01, 4.0, 19.0, 200.0, 2.0**10, 2.0**40):
        for x in (r + c - distance, r + c + distance):
            with mpmath.workdps(60):
                expected = float(
                    1 / (1 + mpmath.exp(mpmath.mpf(c) - mpmath.mpf(x))) - 1 / (1 + mpmath.exp(-mpmath.mpf(r)))
                )
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), x


def test_leaky_relu_has_the_ratio_1_plus_w_between_its_2_slopes():
    """At every fixed test problem of `LeakyReLU`, the function rises ``1 + w`` times as fast right of its root as left
    of it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_LEAKY_RELU_NUMBER)
    c, h = 0.25, 0.5

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        [w] = candidate.id.param_values
        rise_right, rise_left = candidate.xc_fun(c + h, c), -candidate.xc_fun(c - h, c)
        assert rise_right / rise_left == pytest.approx(1.0 + w, rel=1e-12), candidate.id


def test_relu_is_constant_up_to_its_bend():
    """Every fixed test problem of `ReLU` is exactly ``-d`` at the lower bound, at the bend ``x = c``, and between
    them."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_RELU_NUMBER)
    c = 0.05

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        d, d1 = candidate.id.param_values
        for x in (-d1, 0.5 * (c - d1), math.nextafter(c, -math.inf), c):
            assert candidate.xc_fun(x, c) == -d, (candidate.id, x)
