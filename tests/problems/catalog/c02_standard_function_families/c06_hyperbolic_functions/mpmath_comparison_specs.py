"""This module holds the data for comparing the hyperbolic functions with mpmath."""

import functools
import math

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


def half_line_function_in_mpmath(function, x, c, r, *_):
    """Return ``function(u) - function(r)`` for a function that is defined from 0 up to infinity, with ``u`` the shifted
    or stretched ``x``."""
    # coth(r) - 1 is about 2*exp(-2*r), so a large r needs many digits
    with mpmath.workdps(200):
        u = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
        return function(u) - function(mpmath.mpf(r))


def hyperbolic_secant_in_mpmath(x, c, r, *_):
    """Return ``sech(x - c) - sech(r)``."""
    with mpmath.workdps(200):
        return mpmath.sech(mpmath.mpf(x) - mpmath.mpf(c)) - mpmath.sech(mpmath.mpf(r))


def c_values_relative_to_root(problem):
    """Return 3 values of ``c`` as fractions of the root ``r`` at ``c = 0``."""
    r = problem.id.param_values[0]
    return 0.0, 0.25 * r, -0.25 * r


def x_values(problem, c):
    """Return x-values from the bounds to a relative distance of ``10^-9`` from the root."""
    a, b, root = problem.a, problem.b, problem.id.param_values[0] + c
    return a, 0.5 * (a + root), root * (1.0 - 1e-9), root * (1.0 + 1e-9), 2.0 * root, b


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=mpmath_function,
        c_values=c_values_relative_to_root,
        x_values_at_each_c=x_values,
        rel_tolerance=1e-12,
    )
    for formula_number, mpmath_function in (
        ((2, 6, 4), functools.partial(half_line_function_in_mpmath, mpmath.coth)),
        ((2, 6, 5), hyperbolic_secant_in_mpmath),
        ((2, 6, 6), functools.partial(half_line_function_in_mpmath, mpmath.csch)),
    )
)
