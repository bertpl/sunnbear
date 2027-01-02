"""This module holds the data for checking that the polylogarithm is finite up to its upper bound, and the Hurwitz zeta
function at its root and its bounds."""

import math

from sunnbear._core.problems.core import CRange
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.finite_values import FiniteValuesSpec


def x_and_c_values_of_polylogarithm(problem):
    """Yield the upper bound, next to which the function's domain ends, and the float below it, for several ``c``."""
    for c in (-0.25, 0.0, 0.25):
        yield math.nextafter(problem.b, -math.inf), c
        yield problem.b, c


def x_and_c_values_of_hurwitz_zeta_function(problem):
    """Yield the root, both bounds and the floats next to the bounds, for ``c = 0`` and both ends of the c-range.

    A test problem without a c-range gives no x-values, because candidate validation rejects it.
    """
    _, d, _, _ = problem.id.param_values
    a, b = problem.a, problem.b
    c_range = c_range_or_rejection_reason(problem)
    if isinstance(c_range, CRange):
        for c in (c_range.c_min, 0.0, c_range.c_max):
            for x in (a, math.nextafter(a, b), 1.0 + (d + c), math.nextafter(b, a), b):
                yield x, c


FINITE_VALUES_SPECS = (
    FiniteValuesSpec(formula_number=(2, 7, 13, 2), x_and_c_values=x_and_c_values_of_polylogarithm),
    FiniteValuesSpec(formula_number=(2, 7, 13, 4), x_and_c_values=x_and_c_values_of_hurwitz_zeta_function),
)
