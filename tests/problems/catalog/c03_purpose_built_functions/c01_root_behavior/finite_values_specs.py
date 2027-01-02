"""This module holds the data for checking that the functions with an irregular root are finite at the root and next to
it, where most of them divide by the distance to the root or take its logarithm."""

import math

from tests.problems.helpers.finite_values import FiniteValuesSpec


def x_and_c_values_next_to_root(_test_problem):
    """Return the root ``x = c`` and the floats next to it, at ``c = 0``, where these floats are the smallest ones, and
    at another ``c``."""
    return [(x, c) for c in (0.0, 0.25) for x in (math.nextafter(c, -math.inf), c, math.nextafter(c, math.inf))]


FINITE_VALUES_SPECS = tuple(
    FiniteValuesSpec(formula_number=(3, 1, 6, i), x_and_c_values=x_and_c_values_next_to_root) for i in range(1, 6)
)
