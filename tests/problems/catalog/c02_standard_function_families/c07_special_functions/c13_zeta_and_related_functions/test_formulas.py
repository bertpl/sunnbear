"""The formulas of the Riemann zeta function and the polylogarithm change their sign next to their root."""

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_RIEMANN_ZETA_NUMBER = (2, 7, 13, 1)
_POLYLOGARITHM_NUMBER = (2, 7, 13, 2)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize(
    "formula_number, root_at_c_0_fun",
    [
        pytest.param(_RIEMANN_ZETA_NUMBER, lambda x0, d, *_: x0 + d, id="riemann_zeta_function"),
        pytest.param(_POLYLOGARITHM_NUMBER, lambda *_: 0.0, id="polylogarithm"),
    ],
)
@pytest.mark.parametrize("c", [0.0, 2.0**-32, -(2.0**-32)])
def test_formula_changes_sign_next_to_its_root(formula_number, root_at_c_0_fun, c):
    """At ``2^_LOG2_DISTANCE_FROM_ROOT`` of the interval's width on each side of its root, or halfway to the bound if
    that is closer, every candidate is nonzero, with the same sign as at the bound on that side.

    On the approach of ``zeta`` to its limit 1, the 2 values of ``zeta`` differ by about ``2^-r*ln(2)*offset``, with
    ``r`` the root and ``offset`` the offset from it.

    A plain difference of the 2 float64 values would therefore be 0 on a band around the root wider than that share of
    the interval's width.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        a, b = candidate.a, candidate.b
        root = root_at_c_0_fun(*candidate.id.param_values) + c
        distance = (b - a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        value_left = candidate.xc_fun(root - min(distance, 0.5 * (root - a)), c)
        value_right = candidate.xc_fun(root + min(distance, 0.5 * (b - root)), c)
        is_positive_at_a = candidate.xc_fun(a, 0.0) > 0.0
        assert (value_left > 0.0) == is_positive_at_a, candidate.id
        assert (value_right > 0.0) != is_positive_at_a, candidate.id
        assert value_left != 0.0, candidate.id
        assert value_right != 0.0, candidate.id
