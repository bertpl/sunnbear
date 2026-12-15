"""These tests cover what the formulas of root behavior (category 3.1) add to a line, a serpentine curve and a
sine:

- the ratio of the 2 slopes of `SplitSlopeLinear`;
- the linear term of `split_power`, which keeps `SplitPowerLinear` and `SplitPowerSerpentine` nonzero next to their
  roots;
- the sign of the 2 sine formulas, which is the sign of their sine, so that they have its roots;
- the jump of `OneSidedDiscontinuity`: ``c`` moves it, and the function takes no value 0 next to it.
"""

import math

import numpy as np
import pytest

from sunnbear._core.problems.catalog.c03_purpose_built_functions.c01_root_behavior.helpers import split_power
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.floats import TINY_LINEAR_TERM_SLOPE


# ==================================================================================================
#  Split slope and split power
# ==================================================================================================
def test_split_slope_linear_has_the_ratio_1_plus_w_between_its_2_slopes():
    """At every candidate of `SplitSlopeLinear`, the function rises ``1 + w`` times as fast right of its root as left of
    it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((3, 1, 1, 1))
    c, h = 0.25, 0.5

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        [w] = candidate.id.param_values
        rise_right, rise_left = candidate.xc_fun(c + h, c), -candidate.xc_fun(c - h, c)
        assert rise_right / rise_left == pytest.approx(1.0 + w, rel=1e-12), candidate.id


@pytest.mark.parametrize(
    "g, q_pos, q_neg, expected",
    [
        (0.5, 1.0, 0.0, 0.25),  # g^2 on the positive side
        (-0.25, 1.0, -0.5, -0.5),  # -sqrt(abs(g)) on the negative side
        (0.0, 1.0, 0.0, 0.0),  # the root
        # 0.5^2001 underflows to 0, so only the linear term is left
        (0.5, 2000.0, 0.0, 0.5 * TINY_LINEAR_TERM_SLOPE),
        (-0.5, 1.0, 2000.0, -0.5 * TINY_LINEAR_TERM_SLOPE),
    ],
)
def test_split_power_raises_each_side_to_its_power_plus_a_tiny_linear_term(g, q_pos, q_neg, expected):
    """`split_power` is ``g^(1 + q_pos)`` for a positive ``g`` and ``-abs(g)^(1 + q_neg)`` otherwise, and only the
    linear term where the power underflows."""
    # --- act --------------------------
    value = split_power(g, q_pos, q_neg)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12, abs=0.0)


@pytest.mark.parametrize(
    "formula_number, compute_root",
    [
        pytest.param((3, 1, 1, 2), lambda c, q_pos: c / (2.0 + q_pos), id="split_power_linear"),
        pytest.param((3, 1, 1, 3), lambda c, q_pos: c, id="split_power_serpentine"),
    ],
)
@pytest.mark.parametrize("c", [0.3, -0.7])
def test_a_split_power_formula_is_0_at_its_root_and_nonzero_next_to_it(formula_number, compute_root, c):
    """At every candidate of `SplitPowerLinear` and `SplitPowerSerpentine`, the function is 0 at its root and has the
    sign of ``g`` at the floats next to it, also where a power underflows to 0.

    Both values of ``c`` put the root away from 0. Next to a root at 0 the floats lie so close together that the
    linear term underflows too.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        q_pos = candidate.id.param_values[0]
        root = compute_root(c, q_pos)
        assert candidate.xc_fun(root, c) == 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, -math.inf), c) < 0.0, candidate.id
        assert candidate.xc_fun(math.nextafter(root, math.inf), c) > 0.0, candidate.id


# ==================================================================================================
#  Sines
# ==================================================================================================
@pytest.mark.parametrize("formula_number", [(3, 1, 2, 1), (3, 1, 2, 2)])
def test_a_sine_formula_has_the_sign_of_its_sine(formula_number):
    """At every candidate of the 2 sine formulas, and at 3 values of ``c`` up to ``pi/2`` from 0, the function has the
    sign of ``g = sin(0.5*pi*n*x - c)`` at x-values across the interval, so it has the ``n`` roots of ``g``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    xs = np.linspace(-1.0, 1.0, 201)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n = candidate.id.param_values[0]
        for c in (-1.5, 0.0, 1.5):
            signs = [math.copysign(1.0, candidate.xc_fun(float(x), c)) for x in xs]
            expected_signs = [math.copysign(1.0, math.sin(0.5 * math.pi * n * float(x) - c)) for x in xs]
            assert signs == expected_signs, (candidate.id, c)


# ==================================================================================================
#  Jump
# ==================================================================================================
@pytest.mark.parametrize("c", [-0.3, 0.0, 0.3])
def test_c_moves_the_jump_and_the_function_takes_no_value_0_beside_it(c):
    """At every candidate of `OneSidedDiscontinuity`, the function is negative at the float below ``x = c``, and at
    least ``d`` at ``x = c`` and at the float above it."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number((3, 1, 3, 1))

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        [d] = candidate.id.param_values
        assert candidate.xc_fun(math.nextafter(c, -math.inf), c) < 0.0, candidate.id
        assert candidate.xc_fun(c, c) >= d, candidate.id
        assert candidate.xc_fun(math.nextafter(c, math.inf), c) >= d, candidate.id
