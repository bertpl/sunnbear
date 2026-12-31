"""The formulas of the sine integral Si and the cosine integral Ci change sign on every wave of the interval."""

import math

import pytest

from sunnbear._core.problems.core import FormulaRegistry
from tests.problems.helpers.fixed_test_problems import load_fixed_test_problems

_SINE_INTEGRAL_NUMBER = (2, 7, 3, 3)
_COSINE_INTEGRAL_NUMBER = (2, 7, 3, 4)


@pytest.mark.parametrize(
    "formula_number, x_first_crest", [(_SINE_INTEGRAL_NUMBER, math.pi), (_COSINE_INTEGRAL_NUMBER, 0.5 * math.pi)]
)
def test_every_wave_of_the_interval_crosses_the_level(formula_number, x_first_crest):
    """At ``c = 0``, a candidate is positive at its crests and negative at its troughs, so its interval holds
    ``2*n - 1`` roots.

    The test problems of ``Si`` with a level below its limit ``pi/2`` are left out, because they have fewer roots.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(formula_number)

    # --- act / assert -----------------
    for candidate in load_fixed_test_problems(formula):
        n = candidate.id.param_values[0]
        if formula_number == _SINE_INTEGRAL_NUMBER and candidate.id.param_values[1] < 0.0:
            continue
        # n can be very large, so the test checks only the first 2, the middle and the last 2 extrema
        for i_extremum in {0.0, min(1.0, 2.0 * n - 2.0), n - 1.0, max(2.0 * n - 3.0, 0.0), 2.0 * n - 2.0}:
            # the crests have an even index, and the troughs an odd one
            sign = 1.0 - 2.0 * (i_extremum % 2.0)
            assert sign * candidate.xc_fun(x_first_crest + i_extremum * math.pi, 0.0) > 0.0, (candidate.id, i_extremum)
