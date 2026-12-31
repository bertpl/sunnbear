"""This module holds the data for comparing Jacobi's theta function 3 with mpmath, at ``c = 0``."""

import math

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.utils.math_functions.special_functions.mpmath_theta_functions import mpmath_jacobi_theta_3_by_gaussian_sum


def first_root_at_c_0(d):
    """Return the first root at ``c = 0``, at a signed distance ``d`` from the crest at 0 for ``d > 0``, and from the
    trough at ``pi/2`` otherwise."""
    if d > 0.0:
        return d
    else:
        return 0.5 * math.pi + d


def jacobi_theta_function_3_in_mpmath(x, _c, q1, _n, d, _d2):
    """Return ``theta_3(x) - theta_3(r)``, the formula at ``c = 0``, with ``r`` its first root."""
    with mpmath.workdps(80):
        value_at_x = mpmath_jacobi_theta_3_by_gaussian_sum(mpmath.mpf(x), q1)
        return value_at_x - mpmath_jacobi_theta_3_by_gaussian_sum(mpmath.mpf(first_root_at_c_0(d)), q1)


def x_values_of_jacobi_theta_function_3(problem, _c):
    """Return the bounds, x-values around the first root, and 1 x-value in the last period."""
    _, n, d, _ = problem.id.param_values
    r = first_root_at_c_0(d)
    return (
        problem.a,
        0.5 * r,
        r - 1e-6 * r,
        r + 1e-6 * (0.5 * math.pi - r),
        0.5 * (r + 0.5 * math.pi),
        n * math.pi + 0.5 * r,
        problem.b,
    )


MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 7, 10, 2),
        mpmath_function=jacobi_theta_function_3_in_mpmath,
        c_values=(0.0,),
        x_values_at_each_c=x_values_of_jacobi_theta_function_3,
        rel_tolerance=1e-12,
    ),
)
