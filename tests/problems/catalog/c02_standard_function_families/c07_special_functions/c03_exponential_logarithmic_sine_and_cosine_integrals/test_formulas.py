"""The exponential integral Ei's formula agrees with mpmath and keeps its precision next to its root."""

import math

import mpmath
import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 3, 1)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root, or 2 floats from the root if that is further.
_LOG2_DISTANCE_FROM_ROOT = -44


def _root_at_c_0(w: float, r: float) -> mpmath.mpf:
    """Return the root of a tuple at ``c = 0``: the zero of Ei at ``w = 0``, and ``r`` at ``w = 1``."""
    if w == 0.0:
        return mpmath.findroot(mpmath.ei, 0.3725)
    else:
        return mpmath.mpf(r)


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(c):
    """Every candidate is nonzero on each side of its root, with the same sign as at the bound on that side, at a
    distance of ``2^-44`` of the interval's width or 2 floats, whichever is larger.

    Toward minus infinity, where ``Ei`` approaches 0, the 2 values of ``Ei`` differ by about ``Ei(r)*offset``, with
    ``offset`` the offset from the root, and next to the singularity by about ``offset/r``, so a plain difference of the
    2 float64 values would be rounding noise on a band around the root.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        w, r, _, _ = candidate.id.param_values
        root = float(_root_at_c_0(w, r)) * math.exp(c)
        # far from 0, this fraction of a narrow interval's width can be less than the spacing of the floats at the root
        distance = max((candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT, 2.0 * math.ulp(root))
        is_positive_at_a = candidate.xc_fun(candidate.a, 0.0) > 0.0
        assert (candidate.xc_fun(root - distance, c) > 0.0) == is_positive_at_a, candidate.id
        assert (candidate.xc_fun(root + distance, c) > 0.0) != is_positive_at_a, candidate.id
        assert candidate.xc_fun(root - distance, c) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) != 0.0, candidate.id


@pytest.mark.parametrize("c", [0.0, 0.01])
def test_formula_agrees_with_mpmath(c):
    """At each recipe's first, middle and last tuple, the formula is within 1e-13 of mpmath, relatively, at x-values
    from the bounds to ``10^-2`` of the interval's width from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.is_param_tuple_valid(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            w, r, _, _ = param_values
            candidate = formula.build_candidate(param_values)
            a, b = candidate.a, candidate.b
            root = float(_root_at_c_0(w, r)) * math.exp(c)
            for x in (a, 0.5 * (a + root), root - 1e-2 * (root - a), root + 1e-2 * (b - root), 0.5 * (root + b), b):
                with mpmath.workdps(100):
                    expected = mpmath.ei(mpmath.mpf(x) * mpmath.mpf(math.exp(-c))) - w * mpmath.ei(mpmath.mpf(r))
                assert candidate.xc_fun(x, c) == pytest.approx(float(expected), rel=1e-13, abs=0.0), (candidate.id, x)
