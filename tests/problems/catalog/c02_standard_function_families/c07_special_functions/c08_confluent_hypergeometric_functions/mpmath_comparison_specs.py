"""This module holds the data for comparing the confluent hypergeometric functions with mpmath."""

import functools
import math

import mpmath

from sunnbear._core.utils.math_functions import HIGHEST_ABS_FUNCTION_VALUE
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_at_fractions_from_a_to_b


# ==================================================================================================
#  Kummer's function M and Tricomi's function U
# ==================================================================================================
def kummer_function_m_in_mpmath(x, c, alpha, beta, d, _a, _b):
    """Return ``M(alpha, beta, x - c) - d``.

    The computation uses 400 digits, because mpmath would lose 2 small changes of the value of ``M`` at fewer digits:

    - an ``alpha`` of -2^-500 changes the value from the 151st digit on;
    - next to a root at 0, ``x`` can be the smallest float64 above 0, which changes the value from the 324th digit on.
    """
    with mpmath.workdps(400):
        return mpmath.hyp1f1(alpha, beta, mpmath.mpf(x) - c) - d


def tricomi_function_u_in_mpmath(x, c, alpha, beta, r, _a, _b):
    """Return ``U(alpha, beta, x*exp(-c)) - U(alpha, beta, r)``, with ``exp(-c)`` rounded to a float64 as in the
    formula."""
    with mpmath.workdps(60):
        u = mpmath.mpf(x) * math.exp(-c)
        return mpmath.hyperu(alpha, beta, u) - mpmath.hyperu(alpha, beta, r)


# ==================================================================================================
#  Whittaker functions
# ==================================================================================================
def whittaker_function_in_mpmath(function, x, c, kappa, mu, _a, _b):
    """Return ``function(kappa, mu, x*exp(-c))``, with ``exp(-c)`` rounded to a float64 as in the formula.

    Return None for a value above `HIGHEST_ABS_FUNCTION_VALUE`. The formula does not reach such a value for a ``c``
    inside its c-range, and the formula of the Whittaker function M can return NaN there.
    """
    with mpmath.workdps(40):
        value = function(kappa, mu, mpmath.mpf(x) * math.exp(-c))
    if abs(float(value)) <= HIGHEST_ABS_FUNCTION_VALUE:
        return value
    else:
        return None


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    *(
        MpmathComparisonSpec(
            formula_number=formula_number,
            mpmath_function=mpmath_function,
            c_values=(0.0, 0.1, -0.1),
            x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 1e-6, 0.03, 0.5, 0.96, 1.0),
            rel_tolerance=1e-13,
        )
        for formula_number, mpmath_function in (
            ((2, 7, 8, 1), kummer_function_m_in_mpmath),
            ((2, 7, 8, 2), tricomi_function_u_in_mpmath),
        )
    ),
    *(
        MpmathComparisonSpec(
            formula_number=formula_number,
            mpmath_function=functools.partial(whittaker_function_in_mpmath, function),
            c_values=(0.0, 0.1, -0.1),
            x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 1e-6, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0),
            rel_tolerance=1e-12,
        )
        for formula_number, function in (((2, 7, 8, 3), mpmath.whitm), ((2, 7, 8, 4), mpmath.whitw))
    ),
)
