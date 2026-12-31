"""This module holds the data for comparing the densities on the whole line with mpmath."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_from_bounds_to_root
from tests.utils.math_functions.distributions.mpmath_log_densities import MPMATH_LOG_DENSITIES

# DISTRIBUTIONS maps each formula number to the prefix of its distribution in `MPMATH_LOG_DENSITIES`.
DISTRIBUTIONS = {
    (2, 8, 1, 1): "normal",
    (2, 8, 1, 2): "students_t",
    (2, 8, 1, 3): "cauchy",
    (2, 8, 1, 4): "logistic",
    (2, 8, 1, 5): "laplace",
    (2, 8, 1, 6): "gumbel",
    (2, 8, 1, 7): "generalized_normal",
    (2, 8, 1, 8): "skew_normal",
    (2, 8, 1, 9): "exponentially_modified_gaussian",
    (2, 8, 1, 10): "generalized_extreme_value",
}


def density_minus_its_value_at_the_root_in_mpmath(log_density, x, c, *param_values):
    """Return ``p(x - c) - p(r)``, computed as ``p(r)*expm1(log p(x - c) - log p(r))``, so that 60 digits suffice where
    the level is close to 1."""
    *shape_values, r, _, _ = param_values
    with mpmath.workdps(60):
        log_density_at_root = log_density(mpmath.mpf(r), *shape_values)
        log_density_ratio = log_density(mpmath.mpf(x) - c, *shape_values) - log_density_at_root
        return mpmath.exp(log_density_at_root) * mpmath.expm1(log_density_ratio)


def x_values(problem, c):
    """Return x-values next to the root, at the mode where the interval holds it, and across the interval."""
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
            density_minus_its_value_at_the_root_in_mpmath, MPMATH_LOG_DENSITIES[distribution]
        ),
        c_values=(0.0,),
        x_values_at_each_c=x_values,
        rel_tolerance=1e-12,
        abs_tolerance=1e-300,
    )
    for formula_number, distribution in DISTRIBUTIONS.items()
)
