"""The formulas of the modified Bessel functions change sign at their root."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry

_FIRST_KIND_NUMBER = (2, 7, 6, 3)
_SECOND_KIND_NUMBER = (2, 7, 6, 4)


@pytest.mark.parametrize("formula_number", [_FIRST_KIND_NUMBER, _SECOND_KIND_NUMBER])
def test_formula_has_opposite_signs_at_the_floats_next_to_its_root(formula_number):
    """At ``c = 0``, every candidate is 0 at its root, and at each of the 2 floats next to the root it has the same sign
    as at the bound on that side."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in formula.build_all_candidates():
        r = candidate.id.param_values[1]
        assert candidate.xc_fun(r, 0.0) == 0.0, candidate.id
        for x, bound in ((math.nextafter(r, 0.0), candidate.a), (math.nextafter(r, math.inf), candidate.b)):
            assert candidate.xc_fun(x, 0.0) != 0.0, candidate.id
            assert (candidate.xc_fun(x, 0.0) > 0.0) == (candidate.xc_fun(bound, 0.0) > 0.0), candidate.id
