"""The normalized sinc function's formula agrees with mpmath and keeps its precision next to its root."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 1, 1)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


def _mpmath_sinc(x: mpmath.mpf) -> mpmath.mpf:
    """Return the normalized sinc function in mpmath, with its limit 1 at 0."""
    if x == 0:
        return mpmath.mpf(1)
    else:
        return mpmath.sinpi(x) / (mpmath.pi * x)


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(c):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate is nonzero, with the same sign as
    at the bound on that side.

    Next to a root close to the maximum at 0, the 2 values of ``sinc`` differ by about ``pi^2*d*offset/3``, with
    ``offset`` the offset from the root, so a plain difference of the 2 float64 values would be 0 on a band around the
    root wider than ``2^-44`` of the interval's width.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        n, d = candidate.id.param_values
        root = n + d + c
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        is_positive_at_a = candidate.xc_fun(candidate.a, 0.0) > 0.0
        assert (candidate.xc_fun(root - distance, c) > 0.0) == is_positive_at_a, candidate.id
        assert (candidate.xc_fun(root + distance, c) > 0.0) != is_positive_at_a, candidate.id
        assert candidate.xc_fun(root - distance, c) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) != 0.0, candidate.id


def test_formula_agrees_with_mpmath():
    """At each recipe's first, middle and last tuple, the formula is within 1e-13 of mpmath, relatively, at x-values
    from the bounds to ``10^-6`` of the interval's width from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)
    c = 0.0

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.check_param_tuple_validity(*t)]
        for n, d in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            candidate = formula.build_candidate((n, d))
            root = n + d
            a, b = candidate.a, candidate.b
            for x in (a, 0.5 * (a + root), root - 1e-6 * (b - a), root + 1e-6 * (b - a), 0.5 * (root + b), b):
                with mpmath.workdps(60):
                    expected = float(_mpmath_sinc(mpmath.mpf(x) - c) - _mpmath_sinc(mpmath.mpf(root)))
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)
