"""The formula of the Hurwitz zeta function is finite on the whole interval."""

import math

from sunnbear._core.problems.core import CRange, FormulaRegistry
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

_FORMULA_NUMBER = (2, 7, 13, 4)


def test_formula_is_finite_on_the_whole_interval():
    """At each fixed test problem, f is finite at the root, at both bounds and at the floats next to them, for every
    ``c`` at an end of the c-range and for ``c = 0``.

    The benchmark's candidate validation rejects a test problem without a c-range, so the test leaves it out. The test
    fails if more than half of the test problems have no c-range, because it would then check too little.
    """
    # --- arrange ----------------------
    candidates = load_fixed_test_problems(FormulaRegistry.formula_from_number(_FORMULA_NUMBER))

    # --- act / assert -----------------
    n_without_c_range = 0
    for candidate in candidates:
        _, d, _, _ = candidate.id.param_values
        a, b = candidate.a, candidate.b
        c_range = c_range_or_rejection_reason(candidate)
        if not isinstance(c_range, CRange):
            n_without_c_range += 1
            continue
        for c in (c_range.c_min, 0.0, c_range.c_max):
            for x in (a, math.nextafter(a, b), 1.0 + (d + c), math.nextafter(b, a), b):
                assert math.isfinite(candidate.xc_fun(x, c)), (candidate.id, x, c)
    assert n_without_c_range <= len(candidates) / 2
