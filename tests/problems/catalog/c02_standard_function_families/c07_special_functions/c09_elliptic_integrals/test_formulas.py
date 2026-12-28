"""The formulas of the incomplete elliptic integrals agree with mpmath and keep their precision next to their root."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

# Each entry holds the number of a formula ``F(x - c) - F(r)``, the parameter that picks the reference point of its
# root, and ``F(x)`` for the formula's parameters as computed with mpmath.
_FORMULAS = [
    pytest.param((2, 7, 9, 1), "n", lambda x, params: mpmath.ellipf(x, 1 - mpmath.mpf(params["m1"])), id="1st-kind"),
    pytest.param((2, 7, 9, 2), "n", lambda x, params: mpmath.ellipe(x, 1 - mpmath.mpf(params["m1"])), id="2nd-kind"),
    pytest.param(
        (2, 7, 9, 5),
        "k",
        lambda x, params: mpmath.ellippi(1 - mpmath.mpf(params["n1"]), x, 1 - mpmath.mpf(params["m1"])),
        id="3rd-kind",
    ),
]
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44
# 1 - m1 needs 300 digits to hold an m1 of 1e-300, and the subtraction of 2 values of the integral of the 3rd kind of up
# to about 1e33 cancels up to about 50 more.
_MPMATH_DIGITS = 400


@pytest.mark.parametrize("formula_number, reference_point_param_name, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(formula_number, reference_point_param_name, mpmath_function, c):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate is nonzero, with the same sign as
    at the bound on that side.

    On a flat point of the integral of the 2nd kind, ``E(r + offset)`` and ``E(r)`` differ by only about
    ``sqrt(m1)*offset``, with ``r`` the root and ``offset`` the offset from it, so subtracting their float64 values
    would give rounding noise on a band around the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        params = dict(zip(formula.param_names, candidate.id.param_values, strict=True))
        root = 0.5 * math.pi * params[reference_point_param_name] + params["d"] + c
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        assert candidate.xc_fun(root - distance, c) < 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) > 0.0, candidate.id


@pytest.mark.parametrize("formula_number, reference_point_param_name, mpmath_function", _FORMULAS)
def test_formula_agrees_with_mpmath(formula_number, reference_point_param_name, mpmath_function):
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, at x-values
    from the bounds to ``10^-6`` of the interval's width from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = list(recipe.tuples())
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            params = dict(zip(formula.param_names, param_values, strict=True))
            candidate = formula.build_candidate(param_values)
            a, b, r = candidate.a, candidate.b, 0.5 * math.pi * params[reference_point_param_name] + params["d"]
            for x in (a, 0.5 * (a + r), r - 1e-6 * (b - a), r + 1e-6 * (b - a), 0.5 * (r + b), b):
                with mpmath.workdps(_MPMATH_DIGITS):
                    expected = float(mpmath_function(mpmath.mpf(x), params) - mpmath_function(mpmath.mpf(r), params))
                assert candidate.xc_fun(x, 0.0) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)
