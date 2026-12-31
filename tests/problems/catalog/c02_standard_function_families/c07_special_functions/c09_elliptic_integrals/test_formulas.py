"""The formulas of the incomplete elliptic integrals keep their precision next to their root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

# Each entry holds the number of a formula ``F(x - c) - F(r)``, and the name of its parameter ``n`` or ``k``. That
# parameter picks the multiple of ``pi/2`` from which ``d`` measures the root.
_FORMULAS = [
    pytest.param((2, 7, 9, 1), "n", id="1st-kind"),
    pytest.param((2, 7, 9, 2), "n", id="2nd-kind"),
    pytest.param((2, 7, 9, 5), "k", id="3rd-kind"),
]
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize("formula_number, reference_point_param_name", _FORMULAS)
@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(formula_number, reference_point_param_name, c):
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
