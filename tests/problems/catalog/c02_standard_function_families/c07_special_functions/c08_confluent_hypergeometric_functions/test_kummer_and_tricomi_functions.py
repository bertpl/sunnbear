"""The formulas of Kummer's function M and Tricomi's function U agree with mpmath at the floats next to a root, and M
has as many roots as the formula's texts say."""

import math

import numpy as np
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.roots_of_candidates import floats_next_to_root, grid_steps_with_root

from .mpmath_comparison_specs import kummer_function_m_in_mpmath, tricomi_function_u_in_mpmath

_KUMMER_FUNCTION_M_NUMBER = (2, 7, 8, 1)
_TRICOMI_FUNCTION_U_NUMBER = (2, 7, 8, 2)


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_kummer_function_m_agrees_with_mpmath_at_the_floats_next_to_a_root(c):
    """At each fixed test problem, the error of ``M`` stays within the limit of `MpmathValue.allowed_abs_error` at the 2
    floats next to a root."""
    # --- arrange ----------------------
    spec = MpmathComparisonSpec(
        formula_number=_KUMMER_FUNCTION_M_NUMBER,
        mpmath_function=kummer_function_m_in_mpmath,
        x_values_at_each_c=lambda candidate, c: floats_next_to_root(candidate, candidate.a, candidate.b, c=c),
    )
    formula = FormulaRegistry.formula_from_number(spec.formula_number)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        mpmath_values = spec.compute_mpmath_values(candidate, c_values=(c,))
        assert spec.find_disagreements(candidate, mpmath_values) == [], candidate.id


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_tricomi_function_u_agrees_with_mpmath_at_the_floats_next_to_a_root(c):
    """At each fixed test problem, ``U`` agrees with mpmath at the 2 floats next to a root.

    The test does not use the limit of `MpmathValue.allowed_abs_error`, because next to a root that limit also accepts a
    value with the wrong sign.

    The allowed error is the larger of 2 values:

    - 1% of the value;
    - 1% of the difference between the function's values at that float and at the next one, which is the larger of the 2
      where a float lies extremely close to the root.

    There, the difference of the function and its level is about as small as the rounding error of a float64, so a
    difference of 2 float64 values could be 0 or have the wrong sign.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_TRICOMI_FUNCTION_U_NUMBER)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        for x in floats_next_to_root(candidate, candidate.a, candidate.b, c=c):
            expected = float(tricomi_function_u_in_mpmath(x, c, *candidate.id.param_values))
            value_at_next_float = float(
                tricomi_function_u_in_mpmath(math.nextafter(x, math.inf), c, *candidate.id.param_values)
            )
            abs_tolerance = 0.01 * abs(value_at_next_float - expected)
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
