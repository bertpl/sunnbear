"""This module holds the data for comparing the densities on a bounded interval or on the circle with mpmath."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.utils.math_functions.distributions.mpmath_log_densities import MPMATH_LOG_DENSITIES

# DISTRIBUTIONS maps each formula number to the prefix of its distribution in `MPMATH_LOG_DENSITIES`, and to its
# support's upper end at its shape parameters, or None for a periodic density, which c only shifts.
DISTRIBUTIONS = {
    (2, 8, 3, 1): ("beta", lambda alpha, beta: 1.0),
    (2, 8, 3, 2): ("von_mises", None),
    (2, 8, 3, 3): ("logit_normal", lambda mu, sigma: 1.0),
    (2, 8, 3, 4): ("irwin_hall", lambda n: n),
    (2, 8, 3, 5): ("wrapped_cauchy", None),
}


def position_on_support(x, c, r, upper_end):
    """Return ``y`` in mpmath: ``x`` stretched about 0 for ``c > 0`` and about the upper end for ``c < 0``, or shifted
    for a periodic density."""
    x, c, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
    if upper_end is None or c == 0:
        return x - c
    elif c > 0:
        return x * r / (r + c)
    else:
        e = mpmath.mpf(upper_end)
        return e - (e - x) * (e - r) / (e - r - c)


def density_minus_its_value_at_the_root_in_mpmath(log_density, upper_end_of, x, c, *param_values):
    """Return ``p(y) - p(r)``, or None where ``y`` lies outside the density's support."""
    *shape_values, r, _, _ = param_values
    upper_end = upper_end_of(*shape_values) if upper_end_of is not None else None
    with mpmath.workdps(60):
        y = position_on_support(x, c, r, upper_end)
        if upper_end is not None and not 0 < y < upper_end:
            return None
        else:
            density_at_root = mpmath.exp(log_density(mpmath.mpf(r), *shape_values))
            return mpmath.exp(log_density(y, *shape_values)) - density_at_root


def c_values(upper_end_of, problem):
    """Return 0, and 2 values of ``c`` as fractions of the root's distance to the nearer end of the support."""
    *shape_values, r, _, _ = problem.id.param_values
    if upper_end_of is not None:
        distance = min(r, upper_end_of(*shape_values) - r)
    else:
        distance = r
    return 0.0, 0.3 * distance, -0.3 * distance


def x_values(problem, c):
    """Return 2 x-values next to the root, and 1 between the root and each bound, which moves with ``c``."""
    root = problem.id.param_values[-3] + c
    a, b = problem.a, problem.b
    return 0.5 * (a + c + root), root * (1.0 - 1e-9), root * (1.0 + 1e-12), 0.5 * (root + b + c)


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(
            density_minus_its_value_at_the_root_in_mpmath, MPMATH_LOG_DENSITIES[distribution], upper_end_of
        ),
        c_values=functools.partial(c_values, upper_end_of),
        x_values_at_each_c=x_values,
        rel_tolerance=1e-12,
        abs_tolerance=1e-300,
    )
    for formula_number, (distribution, upper_end_of) in DISTRIBUTIONS.items()
)
