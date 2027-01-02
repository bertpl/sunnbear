"""This module holds the data for checking that the signed reciprocal power is finite at its pole and next to it."""

import math

from tests.problems.helpers.finite_values import FiniteValuesSpec


def x_and_c_values_of_signed_reciprocal_power(problem):
    """Yield the pole ``c/(1 + p)`` and the floats next to it, for several ``c``."""
    [p] = problem.id.param_values
    for c in (0.0, 0.3, -0.7):
        pole = c / (1.0 + p)
        for x in (math.nextafter(pole, -math.inf), pole, math.nextafter(pole, math.inf)):
            yield x, c


FINITE_VALUES_SPECS = (
    FiniteValuesSpec(formula_number=(2, 3, 5), x_and_c_values=x_and_c_values_of_signed_reciprocal_power),
)
