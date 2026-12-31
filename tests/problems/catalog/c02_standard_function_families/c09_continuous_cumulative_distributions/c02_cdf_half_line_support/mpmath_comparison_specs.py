"""This module holds the data for comparing the cumulative distributions on the half-line with mpmath."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.utils.math_functions.distributions.mpmath_cdf_differences import MPMATH_CDF_DIFFERENCES

# DISTRIBUTIONS maps each formula number to its distribution's key in `MPMATH_CDF_DIFFERENCES`.
DISTRIBUTIONS = {
    (2, 9, 2, 1): "gamma",
    (2, 9, 2, 2): "chi_squared",
    (2, 9, 2, 3): "log_normal",
    (2, 9, 2, 4): "weibull",
    (2, 9, 2, 5): "f_distribution",
    (2, 9, 2, 6): "inverse_gaussian",
    (2, 9, 2, 7): "inverse_gamma",
    (2, 9, 2, 8): "log_logistic",
    (2, 9, 2, 9): "chi",
    (2, 9, 2, 10): "burr_xii",
}


def cdf_minus_its_value_at_the_root_in_mpmath(cdf_difference, x, c, *param_values):
    """Return ``F(x - c) - F(r)``."""
    *shape_values, r, _, _ = param_values
    with mpmath.workdps(60):
        return cdf_difference(mpmath.mpf(r), mpmath.mpf(x) - c, *shape_values)


def x_values(problem, c):
    """Return x-values next to the root and across the interval.

    A lower bound of 0 is left out, because it is the end of the support.
    """
    a, b, root = problem.a, problem.b, problem.id.param_values[-3] + c
    values = (0.5 * (a + root), root * (1.0 - 1e-9), root * (1.0 + 1e-12), 0.5 * (root + b), b)
    if a > 0.0:
        return a, *values
    else:
        return values


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(
            cdf_minus_its_value_at_the_root_in_mpmath, MPMATH_CDF_DIFFERENCES[distribution]
        ),
        c_values=(0.0,),
        x_values_at_each_c=x_values,
        rel_tolerance=1e-12,
        abs_tolerance=1e-300,
    )
    for formula_number, distribution in DISTRIBUTIONS.items()
)
