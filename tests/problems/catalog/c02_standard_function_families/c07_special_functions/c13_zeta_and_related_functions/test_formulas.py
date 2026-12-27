"""The formulas of the Riemann zeta function and the polylogarithm change their sign next to their root, and the zeta
function's formula agrees with mpmath."""

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 13, 1)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize(
    "formula_number, root_at_c_0_fun",
    [
        pytest.param((2, 7, 13, 1), lambda r, *_: r, id="riemann_zeta_function"),
        pytest.param((2, 7, 13, 2), lambda *_: 0.0, id="polylogarithm"),
    ],
)
@pytest.mark.parametrize("c", [0.0, 2.0**-30, -(2.0**-30)])
def test_formula_changes_sign_next_to_its_root(formula_number, root_at_c_0_fun, c):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate is nonzero, with the same sign as
    at the bound on that side.

    On the approach of ``zeta`` to its limit 1, the 2 values of ``zeta`` differ by about ``2^-r*ln(2)*offset``, with
    ``offset`` the offset from the root, so a plain difference of the 2 float64 values would be 0 on a band around the
    root wider than ``2^-44`` of the interval's width.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        root = root_at_c_0_fun(*candidate.id.param_values) + c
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
        tuples = [t for t in recipe.tuples() if formula.is_param_tuple_valid(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            r, _, _ = param_values
            candidate = formula.build_candidate(param_values)
            a, b = candidate.a, candidate.b
            for x in (a, 0.5 * (a + r), r - 1e-6 * (b - a), r + 1e-6 * (b - a), 0.5 * (r + b), b):
                with mpmath.workdps(150):
                    expected = float(mpmath.zeta(mpmath.mpf(x) - c) - mpmath.zeta(mpmath.mpf(r)))
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)
