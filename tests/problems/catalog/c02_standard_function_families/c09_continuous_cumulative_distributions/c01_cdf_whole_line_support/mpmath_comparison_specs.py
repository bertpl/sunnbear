"""This module holds the data for comparing the cumulative distributions on the whole line with mpmath."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_from_bounds_to_root
from tests.utils.math_functions.distributions.mpmath_cdf_differences import MPMATH_CDF_DIFFERENCES

# DISTRIBUTIONS maps each formula number to the prefix of its distribution in `MPMATH_CDF_DIFFERENCES`.
DISTRIBUTIONS = {
    (2, 9, 1, 1): "normal",
    (2, 9, 1, 2): "students_t",
    (2, 9, 1, 3): "cauchy",
    (2, 9, 1, 4): "logistic",
    (2, 9, 1, 5): "laplace",
    (2, 9, 1, 6): "gumbel",
    (2, 9, 1, 7): "generalized_normal",
    (2, 9, 1, 8): "skew_normal",
    (2, 9, 1, 9): "exponentially_modified_gaussian",
    (2, 9, 1, 10): "generalized_extreme_value",
}


def cdf_minus_its_value_at_the_root_in_mpmath(cdf_difference, x, c, *param_values):
    """Return ``F(x - c) - F(r)``."""
    *shape_values, r, _, _ = param_values
    with mpmath.workdps(60):
        return cdf_difference(mpmath.mpf(r), mpmath.mpf(x) - c, *shape_values)


def x_values(problem, c):
    """Return x-values next to the root, at 0 where the interval holds it, and across the interval."""
    values = x_values_from_bounds_to_root(
        lambda problem, c: problem.id.param_values[-3] + c,
        x_values_close_to_root=lambda _problem, root: (root * (1.0 - 1e-9), root * (1.0 + 1e-12)),
    )(problem, c)
    if problem.a < 0.0 < problem.b:
        return *values, 0.0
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
        rel_tolerance=1e-11,
        abs_tolerance=1e-300,
    )
    for formula_number, distribution in DISTRIBUTIONS.items()
)
