"""These tests cover these properties of the activation function formulas:

- the full precision of every formula next to its root;
- the agreement with mpmath of `LogisticSigmoid`;
- the ratio of the 2 slopes of `LeakyReLU`;
- the flat part of `ReLU`.
"""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

from .mpmath_comparison_specs import MPMATH_ACTIVATIONS

_LEAKY_RELU_NUMBER = (2, 11, 7)
_LOGISTIC_SIGMOID_NUMBER = (2, 11, 8)
_RELU_NUMBER = (2, 11, 9)


def test_the_tested_formulas_are_exactly_the_activation_function_formulas():
    """`MPMATH_ACTIVATIONS`, `_LEAKY_RELU_NUMBER`, `_LOGISTIC_SIGMOID_NUMBER` and `_RELU_NUMBER` name exactly the
    formulas of the category "Activation functions"."""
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


@pytest.mark.parametrize(
    "formula_number, root_at_c_0_fun",
    [
        *((number, lambda *param_values: 0.0) for number in (*MPMATH_ACTIVATIONS, _LEAKY_RELU_NUMBER)),
        (_LOGISTIC_SIGMOID_NUMBER, lambda r, d1, d2: r),
        (_RELU_NUMBER, lambda d, d1: d),
    ],
)
@pytest.mark.parametrize("c", [0.05, -0.07])
def test_formula_changes_sign_at_the_floats_next_to_its_root(formula_number, root_at_c_0_fun, c):
    """Every candidate has opposite signs at the 2 floats next to its root, and is 0 at the root itself if that root is
    ``x = c``.

    In the formulas of `MPMATH_ACTIVATIONS`, subtracting ``A(-x0)`` from ``A(x - c - x0)`` would make the function
    exactly 0 on an interval around the root. The test leaves out ``c = 0``, where the floats next to a root ``x = c``
    are subnormal.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root_at_c_0 = root_at_c_0_fun(*candidate.id.param_values)
        root = root_at_c_0 + c
        below = candidate.xc_fun(math.nextafter(root, -math.inf), c)
        above = candidate.xc_fun(math.nextafter(root, math.inf), c)
        assert below < 0.0 < above or above < 0.0 < below, candidate.id
        # for any other root_at_c_0, the exact root is rarely a float, so f is not 0 at the rounded root
        if root_at_c_0 == 0.0:
            assert candidate.xc_fun(root, c) == 0.0, candidate.id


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
    """At every candidate of `LeakyReLU`, the function rises ``1 + w`` times as fast right of its root as left of it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_LEAKY_RELU_NUMBER)
    c, h = 0.25, 0.5

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        [w] = candidate.id.param_values
        rise_right, rise_left = candidate.xc_fun(c + h, c), -candidate.xc_fun(c - h, c)
        assert rise_right / rise_left == pytest.approx(1.0 + w, rel=1e-12), candidate.id


def test_relu_is_constant_up_to_its_bend():
    """Every candidate of `ReLU` is exactly ``-d`` at the lower bound, at the bend ``x = c``, and between them."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_RELU_NUMBER)
    c = 0.05

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        d, d1 = candidate.id.param_values
        for x in (-d1, 0.5 * (c - d1), math.nextafter(c, -math.inf), c):
            assert candidate.xc_fun(x, c) == -d, (candidate.id, x)
