"""This module holds the data for checking that the tangent across its poles and the secant are finite at their poles
and next to them."""

import math

import mpmath

from sunnbear._core.problems.catalog.c02_standard_function_families.c05_trigonometric_functions.f05_secant import (
    smallest_positive_root_of_secant_minus_level,
)
from sunnbear._core.problems.core import CRange
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.finite_values import FiniteValuesSpec


# ==================================================================================================
#  Tangent across its poles
# ==================================================================================================
def x_and_c_values_of_tangent_across_poles(problem):
    """Yield poles of the tangent, the odd integers, at ``c = 0``: those closest to 0, and others spread over the
    interval up to its bounds."""
    highest_pole = 2 * math.floor(0.5 * (problem.b + 1.0)) - 1
    poles = {*range(1, min(highest_pole, 1023) + 1, 2)}
    poles |= {2 * math.ceil(0.5 * highest_pole * 2.0 ** (-0.05 * i)) - 1 for i in range(600)}
    for pole in sorted(poles):
        yield float(-pole), 0.0
        yield float(pole), 0.0


# ==================================================================================================
#  Secant
# ==================================================================================================
def poles_of_secant_with_index_and_c(problem):
    """Yield the index ``i`` of a pole, a value of ``c``, and the pole's x-value at that ``c``.

    - The poles are the 1st, the 2nd and the last one of the interval, counted from the upper bound.
    - The values of ``c`` are 0 and both ends of the c-range. For a test problem without a c-range, which candidate
      validation rejects, ``c`` is only 0.

    A test problem with ``n = 0`` has no pole in its interval, so this function yields nothing for it.
    """
    n, d, _ = problem.id.param_values
    if n < 1.0:
        return
    c_values = [0.0]
    c_range = c_range_or_rejection_reason(problem)
    if isinstance(c_range, CRange):
        c_values += [c_range.c_min, c_range.c_max]
    for c in c_values:
        for i in sorted({i for i in (1, 2, int(n)) if i <= n}):
            # Where the root lies close to the pole at pi/2, computing the i-th pole in float64 would give a value that
            # is several floats off.
            with mpmath.workdps(50):
                if c >= 0.0:
                    stretch_factor = 1
                else:
                    distance_from_root_to_pole = mpmath.pi / 2 - smallest_positive_root_of_secant_minus_level(d)
                    stretch_factor = distance_from_root_to_pole / (distance_from_root_to_pole - c)
                pole = float(mpmath.pi / 2 - i * mpmath.pi / stretch_factor + max(c, 0.0))
            yield i, c, pole


def x_and_c_values_of_secant(problem):
    """Yield each pole of `poles_of_secant_with_index_and_c` and the floats next to it, on both sides."""
    for _, c, pole in poles_of_secant_with_index_and_c(problem):
        for n_ulps in range(-4, 5):
            yield pole + n_ulps * math.ulp(pole), c


FINITE_VALUES_SPECS = (
    FiniteValuesSpec(formula_number=(2, 5, 4), x_and_c_values=x_and_c_values_of_tangent_across_poles),
    FiniteValuesSpec(formula_number=(2, 5, 5), x_and_c_values=x_and_c_values_of_secant),
)
