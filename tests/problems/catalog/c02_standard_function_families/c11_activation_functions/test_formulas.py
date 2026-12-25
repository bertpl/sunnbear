"""Every activation function formula keeps full precision next to its root ``x = c``, and agrees with mpmath."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry


def _mpmath_elu(y, alpha):
    """Return ``ELU(y)`` in mpmath: ``y`` for ``y > 0``, and ``alpha*expm1(y)`` otherwise."""
    if y > 0:
        return y
    else:
        return alpha * mpmath.expm1(y)


# _ACTIVATIONS maps each formula number to the formula's activation function in mpmath; ELU's takes its alpha.
_ACTIVATIONS = {
    (2, 11, 1): lambda y, alpha: y * mpmath.ncdf(y),
    (2, 11, 2): lambda y, alpha: y / (1 + mpmath.exp(-y)),
    (2, 11, 3): lambda y, alpha: mpmath.log(1 + mpmath.exp(y)),
    (2, 11, 4): _mpmath_elu,
    (2, 11, 5): lambda y, alpha: y * mpmath.tanh(mpmath.log(1 + mpmath.exp(y))),
    (2, 11, 6): lambda y, alpha: y / (1 + abs(y)),
}


def test_the_activations_name_every_activation_function_formula():
    """`_ACTIVATIONS` names exactly the formulas of the category "Activation functions"."""
    # --- act --------------------------
    formula_numbers_in_category = {
        formula.number for formula in FormulaRegistry.formulas() if formula.number[:2] == (2, 11)
    }

    # --- assert -----------------------
    assert set(_ACTIVATIONS) == formula_numbers_in_category


@pytest.mark.parametrize("formula_number", _ACTIVATIONS)
@pytest.mark.parametrize("c", [0.05, -0.07])
def test_formula_changes_sign_at_the_floats_next_to_its_root(formula_number, c):
    """Every candidate is 0 at its root ``x = c`` and nonzero, with opposite signs, at the 2 floats next to the root.

    Subtracting the 2 values of the activation would make the function exactly 0 on an interval around the root. The
    test leaves out ``c = 0``, where the floats next to the root are subnormal.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        below = candidate.xc_fun(math.nextafter(c, -math.inf), c)
        above = candidate.xc_fun(math.nextafter(c, math.inf), c)
        assert candidate.xc_fun(c, c) == 0.0, candidate.id
        assert below < 0.0 < above or above < 0.0 < below, candidate.id


@pytest.mark.parametrize("formula_number", _ACTIVATIONS)
def test_formula_agrees_with_mpmath(formula_number):
    """At the first, middle and last candidate of each recipe, the formula is within 1e-12 of mpmath's
    ``A(x - c - x0) - A(-x0)``, relatively, at x-values next to the root and across the interval."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    activation = _ACTIVATIONS[formula_number]
    c = 0.0

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.is_param_tuple_valid(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            candidate = formula.build_candidate(param_values)
            *alpha_values, x0, a, b = param_values
            alpha_value = alpha_values[0] if alpha_values else None
            for x in (a, 0.5 * a, -1e-9, 1e-12, 0.5 * b, b):
                with mpmath.workdps(60):
                    expected = float(
                        activation(mpmath.mpf(x) - c - mpmath.mpf(x0), alpha_value)
                        - activation(-mpmath.mpf(x0), alpha_value)
                    )
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=1e-300), (candidate.id, x)
