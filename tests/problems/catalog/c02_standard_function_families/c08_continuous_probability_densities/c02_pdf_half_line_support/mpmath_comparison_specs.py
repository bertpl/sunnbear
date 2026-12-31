"""This module holds the data for comparing the densities on the half-line with mpmath."""

import functools
import math

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_from_bounds_to_root
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position
from tests.utils.math_functions.distributions.mpmath_log_densities import MPMATH_LOG_DENSITIES

# DISTRIBUTIONS maps each formula number to its distribution's key in `MPMATH_LOG_DENSITIES`.
DISTRIBUTIONS = {
    (2, 8, 2, 1): "gamma",
    (2, 8, 2, 2): "chi_squared",
    (2, 8, 2, 3): "log_normal",
    (2, 8, 2, 4): "weibull",
    (2, 8, 2, 5): "f_distribution",
    (2, 8, 2, 6): "inverse_gaussian",
    (2, 8, 2, 7): "inverse_gamma",
    (2, 8, 2, 8): "log_logistic",
    (2, 8, 2, 9): "chi",
    (2, 8, 2, 10): "burr_xii",
}


def density_minus_its_value_at_the_root_in_mpmath(log_density, x, c, *param_values):
    """Return ``p(y) - p(r)``, or None where ``y`` lies at or below 0, outside the density's support.

    ``y`` is the position on the density's axis: ``x*r/(r + c)`` for ``c > 0``, ``x - c`` otherwise. The difference is
    computed as ``p(r)*expm1(log p(y) - log p(r))``, so that 60 digits suffice where the level is close to 1.
    """
    *shape_values, r, _, _ = param_values
    with mpmath.workdps(60):
        y = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
        if y <= 0:
            return None
        else:
            log_density_at_root = log_density(mpmath.mpf(r), *shape_values)
            log_density_ratio = log_density(y, *shape_values) - log_density_at_root
            return mpmath.exp(log_density_at_root) * mpmath.expm1(log_density_ratio)


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(
            density_minus_its_value_at_the_root_in_mpmath, MPMATH_LOG_DENSITIES[distribution]
        ),
        c_values=(0.0, 0.5, -0.5),
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, c: problem.id.param_values[-3] + c,
            x_values_close_to_root=lambda _problem, root: (root * (1.0 - 1e-9), root * (1.0 + 1e-12)),
        ),
        rel_tolerance=1e-12,
        abs_tolerance=1e-300,
    )
    for formula_number, distribution in DISTRIBUTIONS.items()
)
