"""The 2 formulas of the exponential integral Ei (2.12.4.1 and 2.12.4.2) agree with mpmath and keep their precision next
to their roots."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

_EI = (2, 12, 4, 1)
_EI_MINUS_A_LEVEL = (2, 12, 4, 2)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


def _root_at_c_0(formula_number, param_values) -> mpmath.mpf:
    """Return the root of a tuple at ``c = 0``: the zero of Ei, or the parameter ``r``."""
    if formula_number == _EI:
        return mpmath.findroot(mpmath.ei, 0.3725)
    else:
        return mpmath.mpf(param_values[0])


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
@pytest.mark.parametrize("formula_number", [_EI, _EI_MINUS_A_LEVEL])
def test_formula_changes_sign_next_to_its_root(formula_number, c):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate is nonzero, with the same sign as
    at the bound on that side.

    Toward minus infinity, where ``Ei`` approaches 0, the 2 values of ``Ei`` differ by about ``Ei(r)*u``, with ``u``
    the offset from the root, and next to the singularity by about ``u/r``, so a plain difference of the 2 float64
    values would be rounding noise on a band around the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = float(_root_at_c_0(formula_number, candidate.id.param_values)) * math.exp(c)
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        is_positive_at_a = candidate.xc_fun(candidate.a, 0.0) > 0.0
        assert (candidate.xc_fun(root - distance, c) > 0.0) == is_positive_at_a, candidate.id
        assert (candidate.xc_fun(root + distance, c) > 0.0) != is_positive_at_a, candidate.id
        assert candidate.xc_fun(root - distance, c) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) != 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 0.01])
@pytest.mark.parametrize("formula_number", [_EI, _EI_MINUS_A_LEVEL])
def test_formula_agrees_with_mpmath(formula_number, c):
    """At each recipe's first, middle and last tuple, the formula is within 1e-13 of mpmath, relatively, at x-values
    from the bounds to ``10^-2`` of the interval's width from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.is_param_tuple_valid(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            candidate = formula.build_candidate(param_values)
            a, b = candidate.a, candidate.b
            root = float(_root_at_c_0(formula_number, param_values)) * math.exp(c)
            for x in (a, 0.5 * (a + root), root - 1e-2 * (root - a), root + 1e-2 * (b - root), 0.5 * (root + b), b):
                with mpmath.workdps(100):
                    expected = mpmath.ei(mpmath.mpf(x) * mpmath.mpf(math.exp(-c)))
                    if formula_number == _EI_MINUS_A_LEVEL:
                        expected -= mpmath.ei(_root_at_c_0(formula_number, param_values))
                assert candidate.xc_fun(x, c) == pytest.approx(float(expected), rel=1e-13, abs=0.0), (candidate.id, x)
