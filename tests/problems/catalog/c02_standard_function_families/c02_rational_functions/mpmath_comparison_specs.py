"""This module holds the data for comparing the rational functions with mpmath."""

import functools
import math

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_from_bounds_to_root

MPMATH_DIGITS = 60


# ==================================================================================================
#  Secular equation
# ==================================================================================================
def terms_of_secular_equation(x, c, n, w):
    """Return the terms ``1``, ``c`` and ``w/(pole - x)`` for each pole.

    The poles are 0 and the integers from 1 to ``n - 1``, the latter moved right by 2^-60, as in the formula.
    """
    poles = [mpmath.mpf(0), *(i + mpmath.mpf(2) ** -60 for i in range(1, int(n)))]
    return [mpmath.mpf(1), mpmath.mpf(c), *(mpmath.mpf(w) / (pole - mpmath.mpf(x)) for pole in poles)]


def secular_equation_in_mpmath(x, c, n, w, _a, _b):
    """Return ``1 + c`` plus the sum of ``w/(pole - x)`` over the poles."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath.fsum(terms_of_secular_equation(x, c, n, w))


def x_values_of_secular_equation(problem, _c):
    """Return both bounds, and x-values between them."""
    a, b = problem.a, problem.b
    return a, math.sqrt(a * b), 0.3 * a + 0.7 * b, b


def abs_tolerance_of_secular_equation(problem, x, c, _expected):
    """Return a few ulps of the sum of the terms' magnitudes."""
    n, w, _, _ = problem.id.param_values
    with mpmath.workdps(MPMATH_DIGITS):
        sum_of_magnitudes = float(mpmath.fsum(abs(term) for term in terms_of_secular_equation(x, c, n, w)))
    return 8 * math.ulp(sum_of_magnitudes)


# ==================================================================================================
#  Serpentine curve and Runge's function
# ==================================================================================================
def curve_minus_its_value_at_the_root_in_mpmath(curve, x, c, r, *_):
    """Return ``curve(x - c) - curve(r)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return curve(mpmath.mpf(x) - mpmath.mpf(c)) - curve(mpmath.mpf(r))


x_values_of_curve = x_values_from_bounds_to_root(
    lambda problem, c: problem.id.param_values[0] + c,
    x_values_close_to_root=lambda _problem, root: (root - 1e-9, root + 1e-9),
)


# ==================================================================================================
#  Hyperbola
# ==================================================================================================
def hyperbola_in_mpmath(x, c, d, _b):
    """Return ``(x - c)/(1 + w*x)`` with ``w = 1/(1 + d)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        w = 1 / (1 + mpmath.mpf(d))
        return (mpmath.mpf(x) - mpmath.mpf(c)) / (1 + w * mpmath.mpf(x))


def x_values_of_hyperbola(problem, c):
    """Return x-values at both bounds, next to the root ``c`` and next to the pole left of -1."""
    b = problem.b
    return -1.0, -1.0 + 2.0**-40, 0.5 * (c - 1.0), c - 1e-9, c, c + 1e-9, 0.5 * b, b


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 2, 1),
        mpmath_function=secular_equation_in_mpmath,
        c_values=(0.0, 0.01),
        x_values_at_each_c=x_values_of_secular_equation,
        abs_tolerance=abs_tolerance_of_secular_equation,
    ),
    # This spec covers the serpentine curve.
    MpmathComparisonSpec(
        formula_number=(2, 2, 3),
        mpmath_function=functools.partial(curve_minus_its_value_at_the_root_in_mpmath, lambda x: x / (1 + x**2)),
        c_values=(0.0, 0.01),
        x_values_at_each_c=x_values_of_curve,
        rel_tolerance=1e-13,
    ),
    # This spec covers Runge's function.
    MpmathComparisonSpec(
        formula_number=(2, 2, 4),
        mpmath_function=functools.partial(curve_minus_its_value_at_the_root_in_mpmath, lambda x: 1 / (1 + 25 * x**2)),
        c_values=(0.0, 0.01),
        x_values_at_each_c=x_values_of_curve,
        rel_tolerance=1e-13,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 2, 5),
        mpmath_function=hyperbola_in_mpmath,
        c_values=(0.0, 0.01, -0.5),
        x_values_at_each_c=x_values_of_hyperbola,
        rel_tolerance=1e-15,
    ),
)
