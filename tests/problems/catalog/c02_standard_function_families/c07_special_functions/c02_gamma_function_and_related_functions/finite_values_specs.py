"""This module holds the data for checking that the digamma, the log-gamma and the polygamma function are finite at
their poles and next to them, also where ``c`` moves the poles."""

import math
import sys

from tests.problems.helpers.finite_values import FiniteValuesSpec

_C_VALUES = (0.0, 2.0**-60, -(2.0**-60), 0.1, -0.1)
# The formulas move each pole right by `POLE_OFFSET`, about 2^-60, so the offsets include values below and above that
# distance.
_OFFSETS_FROM_A_POLE = (
    0.0,
    *(side * offset for side in (-1.0, 1.0) for offset in (5e-324, 2.0**-60, 2.0**-52, 2.0**-40)),
)


def x_and_c_values_at_shifted_poles(problem):
    """Yield x-values at and next to each pole in the interval: 0 and the negative integers, shifted by ``c``."""
    for pole in range(math.ceil(problem.a), min(math.floor(problem.b), 0) + 1):
        for c in _C_VALUES:
            for offset in _OFFSETS_FROM_A_POLE:
                yield pole + c + offset, c


def x_and_c_values_of_polygamma_function(problem):
    """Yield x-values at and next to the poles ``1 - m`` and 0, which ``c`` moves by stretching x about ``-m``.

    A test problem with ``m = 0`` or ``b < 0`` has no poles in its interval.
    """
    _, m, r, _, b = problem.id.param_values
    if m > 0.0 and b > 0.0:
        for pole in (1.0 - m, 0.0):
            for c in _C_VALUES:
                moved_pole = -m + (pole + m) * (r + m + c) / (r + m)
                for offset in _OFFSETS_FROM_A_POLE:
                    yield moved_pole + offset, c


FINITE_VALUES_SPECS = (
    # This spec covers the digamma function.
    FiniteValuesSpec(formula_number=(2, 7, 2, 3), x_and_c_values=x_and_c_values_at_shifted_poles),
    # This spec covers the log-gamma function.
    FiniteValuesSpec(formula_number=(2, 7, 2, 4), x_and_c_values=x_and_c_values_at_shifted_poles),
    # At the 1 or 2 floats closest to a pole, the polygamma function of a high order exceeds
    # `HIGHEST_ABS_FUNCTION_VALUE`, the limit of the other formulas. The formula's condition on ``n`` only
    # ensures that the function is finite there.
    FiniteValuesSpec(
        formula_number=(2, 7, 2, 8),
        x_and_c_values=x_and_c_values_of_polygamma_function,
        highest_abs_value=sys.float_info.max,
    ),
)
