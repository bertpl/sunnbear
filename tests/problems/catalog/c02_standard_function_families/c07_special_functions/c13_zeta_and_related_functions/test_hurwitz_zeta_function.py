"""The formula of the Hurwitz zeta function is finite on the whole interval."""

import math

from sunnbear._core.problems.core import CRange, FormulaRegistry
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.recipe_candidates import first_middle_and_last_candidate_per_recipe

_FORMULA_NUMBER = (2, 7, 13, 4)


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
