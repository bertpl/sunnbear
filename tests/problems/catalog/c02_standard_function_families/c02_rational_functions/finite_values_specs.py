"""This module holds the data for checking that the secular equation is finite at the integers and next to them."""

import math

from tests.problems.helpers.finite_values import FiniteValuesSpec


def x_and_c_values_of_secular_equation(problem):
    """Yield each integer inside the interval and the next float, at ``c = 0``.

    A pole lies between these 2 floats.
    """
    for i in range(1, math.ceil(problem.b)):
        yield float(i), 0.0
        yield math.nextafter(i, math.inf), 0.0


FINITE_VALUES_SPECS = (FiniteValuesSpec(formula_number=(2, 2, 1), x_and_c_values=x_and_c_values_of_secular_equation),)
