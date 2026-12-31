"""The normalized sinc function's formula keeps its precision next to its root."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 1, 1)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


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
