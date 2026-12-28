"""The formulas of the error function and the functions related to it agree with mpmath, and keep their precision next
to their root."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry


def _mpmath_dawson_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Dawson function from mpmath's ``erfi``."""
    return mpmath.sqrt(mpmath.pi) / 2 * mpmath.exp(-x * x) * mpmath.erfi(x)


# Each entry holds the number of a formula ``F(x - c) - F(r)``, and ``F`` as computed with mpmath.
_FORMULAS = [
    pytest.param((2, 7, 4, 1), mpmath.fresnelc, id="fresnel_integral_c"),
    pytest.param((2, 7, 4, 2), mpmath.fresnels, id="fresnel_integral_s"),
    pytest.param((2, 7, 4, 3), mpmath.erfi, id="imaginary_error_function"),
    pytest.param((2, 7, 4, 4), _mpmath_dawson_function, id="dawson_function"),
    pytest.param((2, 7, 4, 5), mpmath.erf, id="error_function"),
]
# mpmath computes the reference values with this many decimal digits, because ``1 - erf(16)`` is about 1e-113.
_MPMATH_DIGITS = 150
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize("formula_number, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(formula_number, mpmath_function, c):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate is nonzero, with the same sign as
    at the bound on that side.

    Next to the root, the 2 values of ``F`` differ by about ``F'(r)*offset``, with ``offset`` the offset from the root,
    and at the triple zero of ``S`` by about ``offset^3``, so a plain difference of the 2 float64 values would be
    rounding noise on a band around the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = candidate.id.param_values[0] + c
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        is_positive_at_a = candidate.xc_fun(candidate.a, 0.0) > 0.0
        assert (candidate.xc_fun(root - distance, c) > 0.0) == is_positive_at_a, candidate.id
        assert (candidate.xc_fun(root + distance, c) > 0.0) != is_positive_at_a, candidate.id
        assert candidate.xc_fun(root - distance, c) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) != 0.0, candidate.id


@pytest.mark.parametrize("formula_number, mpmath_function", _FORMULAS)
@pytest.mark.parametrize("c", [0.0, 0.01])
def test_formula_agrees_with_mpmath(formula_number, mpmath_function, c):
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, at x-values
    from the bounds to ``10^-6`` of the interval's width from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.check_param_tuple_validity(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            candidate = formula.build_candidate(param_values)
            a, b, r = candidate.a, candidate.b, param_values[0]
            root = r + c
            for x in (a, 0.5 * (a + root), root - 1e-6 * (b - a), root + 1e-6 * (b - a), 0.5 * (root + b), b):
                with mpmath.workdps(_MPMATH_DIGITS):
                    expected = float(mpmath_function(mpmath.mpf(x) - mpmath.mpf(c)) - mpmath_function(mpmath.mpf(r)))
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-12, abs=0.0), (candidate.id, x)


@pytest.mark.parametrize("formula_number, mpmath_function", _FORMULAS)
def test_param_conditions_leave_1_root_in_the_interval(formula_number, mpmath_function):
    """On a grid of parameter values, the parameter conditions accept only tuples whose formula keeps 1 sign on each
    side of the root at ``c = 0``, and accept every tuple of the formula's recipes."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)
    grid = [
        (r, d1, d2)
        for r in (0.0, 0.2, 0.33, 0.7, 0.95, 1.2, 1.35, 1.6, 1.7, 1.95)
        for d1 in (0.03, 0.2, 0.5, 5.0)
        for d2 in (0.03, 0.2, 0.5, 0.8, 5.0)
    ]
    recipe_tuples = [t for recipe in formula.recipes() for t in recipe.tuples()]

    # --- act --------------------------
    accepted_on_grid = [t for t in grid if formula.check_param_tuple_validity(*t)]

    # --- assert -----------------------
    assert len(accepted_on_grid) > 0
    assert all(formula.check_param_tuple_validity(*t) for t in recipe_tuples)
    for r, d1, d2 in accepted_on_grid:
        f = formula.bind_xc_fun((r, d1, d2))
        n = 400
        signs_left = {f(r - d1 * i / n, 0.0) > 0.0 for i in range(1, n + 1)}
        signs_right = {f(r + d2 * i / n, 0.0) > 0.0 for i in range(1, n + 1)}
        assert len(signs_left) == len(signs_right) == 1, (r, d1, d2)
        assert signs_left != signs_right, (r, d1, d2)
