"""This module holds the data for checking that the Weierstrass elliptic and zeta functions are finite at their poles
and next to them, also where ``c`` moves the poles."""

import math

from tests.problems.helpers.finite_values import FiniteValuesSpec

# An argument closer than 2^-60 to a pole is moved to that distance from it (`argument_moved_off_poles`), so the offsets
# include values below and above that distance.
_OFFSETS_FROM_A_POLE = (
    0.0,
    *(side * offset for side in (-1.0, 1.0) for offset in (5e-324, 2.0**-61, 2.0**-60, 2.0**-52)),
)


def x_and_c_values_at_3_poles(problem):
    """Yield x-values at and next to the first, the middle and the last pole in or next to the interval.

    The poles are the even integers, shifted by ``c``.
    """
    first_index, last_index = math.floor(0.5 * problem.a), math.floor(0.5 * problem.b)
    for index in sorted({first_index, (first_index + last_index) // 2, last_index}):
        for c in (0.0, 2.0**-60, -(2.0**-60), 0.1, -0.1):
            for offset in _OFFSETS_FROM_A_POLE:
                yield 2.0 * index + c + offset, c


FINITE_VALUES_SPECS = tuple(
    FiniteValuesSpec(formula_number=formula_number, x_and_c_values=x_and_c_values_at_3_poles)
    # These are the elliptic function and the zeta function.
    for formula_number in ((2, 7, 12, 1), (2, 7, 12, 2))
)
