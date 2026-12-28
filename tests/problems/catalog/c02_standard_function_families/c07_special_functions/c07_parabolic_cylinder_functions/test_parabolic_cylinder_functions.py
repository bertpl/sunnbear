"""The formulas of the parabolic cylinder functions D and V agree with mpmath, change sign at their roots, and have as
many roots as their texts say."""

import mpmath
import numpy as np
import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe
from tests.problems.helpers.roots_of_candidates import floats_next_to_root, grid_steps_with_root

_PARABOLIC_CYLINDER_FUNCTION_D_NUMBER = (2, 7, 7, 1)
_PARABOLIC_CYLINDER_FUNCTION_V_NUMBER = (2, 7, 7, 2)
# mpmath adds the order to numbers near 1, so it needs more than 151 digits to keep an order of 2^-500.
_MPMATH_DIGITS = 200
# An even grid of this size separates the roots of both functions: at the orders up to 40 in magnitude, they lie at
# least 0.49 apart, and the widest interval with several roots is 80 wide.
_N_GRID_VALUES = 200


def _parabolic_cylinder_function_d_reference(x: float, c: float, nu: float, d: float, *_: float) -> mpmath.mpf:
    """Return ``D_nu(x - c) - d``."""
    return mpmath.pcfd(nu, mpmath.mpf(x) - c) - d


def _parabolic_cylinder_function_v_reference(x: float, c: float, alpha: float, *_: float) -> mpmath.mpf:
    """Return ``V(alpha, x - c)``.

    At ``x = c``, this is the closed form of ``V(alpha, 0)`` (DLMF 12.2.8), because mpmath's ``pcfv`` raises an error
    where that value is exactly 0, such as at ``alpha = -4.5``.
    """
    if x == c:
        half_alpha = mpmath.mpf(alpha) / 2
        numerator = mpmath.pi * 2 ** (half_alpha + 0.25)
        return numerator * mpmath.rgamma(0.75 - half_alpha) ** 2 * mpmath.rgamma(0.25 + half_alpha)
    else:
        return mpmath.pcfv(alpha, mpmath.mpf(x) - c)


_PARAMETRIZE_FORMULAS_WITH_REFERENCE = pytest.mark.parametrize(
    "formula_number, reference",
    [
        pytest.param(
            _PARABOLIC_CYLINDER_FUNCTION_D_NUMBER,
            _parabolic_cylinder_function_d_reference,
            id="parabolic_cylinder_function_d",
        ),
        pytest.param(
            _PARABOLIC_CYLINDER_FUNCTION_V_NUMBER,
            _parabolic_cylinder_function_v_reference,
            id="parabolic_cylinder_function_v",
        ),
    ],
)


@_PARAMETRIZE_FORMULAS_WITH_REFERENCE
@pytest.mark.parametrize("c", [0.0, 0.1])
def test_formula_agrees_with_mpmath(formula_number, reference, c):
    """At each recipe's first, middle and last tuple, the formula agrees with mpmath within a relative error of 1e-13,
    across the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        a, b = candidate.a, candidate.b
        for share in (0.0, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0):
            x = a + share * (b - a)
            with mpmath.workdps(_MPMATH_DIGITS):
                expected = float(reference(x, c, *candidate.id.param_values))
            assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)


@_PARAMETRIZE_FORMULAS_WITH_REFERENCE
def test_formula_changes_sign_at_the_floats_next_to_a_root(formula_number, reference):
    """At each recipe's first, middle and last tuple, the formula has the sign of mpmath's function at the 2 floats next
    to the leftmost, the middle and the rightmost root, or is 0 where a float is the exact root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    c = 0.1

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        steps = grid_steps_with_root(candidate, np.linspace(candidate.a, candidate.b, _N_GRID_VALUES), c=c)
        assert steps, candidate.id
        for step in (steps[0], steps[len(steps) // 2], steps[-1]):
            for x in floats_next_to_root(candidate, *step, c=c):
                with mpmath.workdps(_MPMATH_DIGITS):
                    expected = reference(x, c, *candidate.id.param_values)
                assert np.sign(candidate.xc_fun(x, c)) == mpmath.sign(expected), (candidate.id, x)


@pytest.mark.parametrize(
    "formula_number, params, expected",
    [
        (_PARABOLIC_CYLINDER_FUNCTION_D_NUMBER, (0.5, 0.0), 1),
        (_PARABOLIC_CYLINDER_FUNCTION_D_NUMBER, (4.0, 0.0), 4),
        (_PARABOLIC_CYLINDER_FUNCTION_D_NUMBER, (4.1, 0.0), 5),
        (_PARABOLIC_CYLINDER_FUNCTION_D_NUMBER, (40.0, 0.0), 40),
        (_PARABOLIC_CYLINDER_FUNCTION_V_NUMBER, (-0.5,), 1),
        (_PARABOLIC_CYLINDER_FUNCTION_V_NUMBER, (-4.0,), 4),
        (_PARABOLIC_CYLINDER_FUNCTION_V_NUMBER, (-4.1,), 5),
        (_PARABOLIC_CYLINDER_FUNCTION_V_NUMBER, (-40.0,), 40),
        (_PARABOLIC_CYLINDER_FUNCTION_V_NUMBER, (1.1,), 1),
        (_PARABOLIC_CYLINDER_FUNCTION_V_NUMBER, (29.9,), 1),
    ],
)
def test_number_of_roots(formula_number, params, expected):
    """For ``nu > 0``, ``D_nu`` has ``nu`` roots, rounded up to an integer. ``V`` has ``-alpha`` roots, rounded up, for
    ``alpha < 0``, and 1 root for an ``alpha`` strictly between an odd positive integer and the next even one."""
    # --- arrange ----------------------
    candidate = FormulaRegistry.formula_from_number(formula_number).build_candidate((*params, -30.0, 30.0))

    # --- act --------------------------
    steps = grid_steps_with_root(candidate, np.linspace(candidate.a, candidate.b, _N_GRID_VALUES), c=0.0)

    # --- assert -----------------------
    assert len(steps) == expected


@pytest.mark.parametrize("alpha", [0.0, 0.5, 1.0, 2.0, 2.5, 3.0, 7.0, 30.0])
def test_parabolic_cylinder_function_v_is_above_0_at_the_rejected_orders_from_0_up(alpha):
    """At an ``alpha >= 0`` that does not lie strictly between an odd integer and the next even one, the function is
    above 0 everywhere, and the formula rejects the interval ``[-8, 8]``, which is valid for ``alpha = 1.5``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_PARABOLIC_CYLINDER_FUNCTION_V_NUMBER)
    candidate = formula.build_candidate((alpha, -36.0, 36.0))

    # --- act --------------------------
    lowest_value = min(candidate.xc_fun(float(x), 0.0) for x in np.linspace(candidate.a, candidate.b, 361))

    # --- assert -----------------------
    assert formula.check_param_tuple_validity(1.5, -8.0, 8.0)
    assert not formula.check_param_tuple_validity(alpha, -8.0, 8.0)
    assert lowest_value > 0.0
