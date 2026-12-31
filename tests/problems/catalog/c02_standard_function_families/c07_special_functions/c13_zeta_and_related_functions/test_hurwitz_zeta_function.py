"""The formula of the Hurwitz zeta function changes its sign at its root, and is finite on the whole interval."""

import math

import pytest

from sunnbear._core.problems.core import CRange, FormulaRegistry
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

_FORMULA_NUMBER = (2, 7, 13, 4)


@pytest.mark.parametrize("relative_root_shift", [0.0, 0.25, -0.25])
def test_formula_changes_sign_next_to_its_root(relative_root_shift):
    """For every candidate, f has the same sign 2 ulps below the root as at the lower bound, and the opposite sign 2
    ulps above the root, also where ``c`` moves the root.

    At the floats directly next to the root, rounding in the root and in the function can decide the sign.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        _, d, d1, d2 = candidate.id.param_values
        # c moves the root by `relative_root_shift` times the distance from the root to the nearer bound
        c = relative_root_shift * min(d - d1, d2 - d)
        root = 1.0 + (d + c)
        distance_from_root = 2.0 * math.ulp(root)
        sign_at_lower_bound = math.copysign(1.0, candidate.xc_fun(candidate.a, 0.0))
        assert sign_at_lower_bound * candidate.xc_fun(root - distance_from_root, c) > 0.0, candidate.id
        assert sign_at_lower_bound * candidate.xc_fun(root + distance_from_root, c) < 0.0, candidate.id


def test_formula_is_finite_on_the_whole_interval():
    """At each recipe's first, middle and last tuple, f is finite at the root, at both bounds and at the floats next to
    them, for every ``c`` at an end of the c-range and for ``c = 0``."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)

    # --- act / assert -----------------
    for candidate in first_middle_and_last_candidate_per_recipe(formula):
        _, d, _, _ = candidate.id.param_values
        a, b = candidate.a, candidate.b
        c_range = c_range_or_rejection_reason(candidate)
        assert isinstance(c_range, CRange), candidate.id
        for c in (c_range.c_min, 0.0, c_range.c_max):
            for x in (a, math.nextafter(a, b), 1.0 + (d + c), math.nextafter(b, a), b):
                assert math.isfinite(candidate.xc_fun(x, c)), (candidate.id, x, c)
