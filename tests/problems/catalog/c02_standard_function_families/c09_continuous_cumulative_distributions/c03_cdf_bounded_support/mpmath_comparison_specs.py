"""This module holds the data for comparing the cumulative distributions on a bounded interval or on the circle with
mpmath."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position
from tests.utils.math_functions.distributions.mpmath_cdf_differences import MPMATH_CDF_DIFFERENCES

# DISTRIBUTIONS maps each formula number to its distribution's key in `MPMATH_CDF_DIFFERENCES`, and to a function that
# gives the support's upper end from the shape parameters. A distribution on the circle has None in place of that
# function, because ``c`` only shifts it.
DISTRIBUTIONS = {
    (2, 9, 3, 1): ("beta", lambda alpha, beta: 1.0),
    (2, 9, 3, 2): ("von_mises", None),
    (2, 9, 3, 3): ("logit_normal", lambda mu, sigma: 1.0),
    (2, 9, 3, 4): ("irwin_hall", lambda n: n),
    (2, 9, 3, 5): ("wrapped_cauchy", None),
}


def cdf_minus_its_value_at_the_root_in_mpmath(cdf_difference, upper_end_of, x, c, *param_values):
    """Return ``F(y) - F(r)``, with ``y`` the shifted or stretched ``x``."""
    *shape_values, r, _, _ = param_values
    upper_end = upper_end_of(*shape_values) if upper_end_of is not None else None
    with mpmath.workdps(60):
        if upper_end is None:
            y = mpmath.mpf(x) - mpmath.mpf(c)
        else:
            y = mpmath_shifted_or_stretched_position(x, c, r, upper_end)
        return cdf_difference(mpmath.mpf(r), y, *shape_values)


def c_values(upper_end_of, problem):
    """Return 0, and values of ``c`` as fractions of the root's distance to the nearer end of the support."""
    *shape_values, r, _, _ = problem.id.param_values
    if upper_end_of is not None:
        distance = min(abs(r), upper_end_of(*shape_values) - r)
    else:
        distance = abs(r)
    return 0.0, 0.3 * distance, -0.3 * distance


def x_values(problem, c):
    """Return x-values next to the root, and across the interval moved by ``c``."""
    root = problem.id.param_values[-3] + c
    a, b = problem.a, problem.b
    return (
        a + c,
        0.5 * (a + c + root),
        root * (1.0 - 1e-9),
        root * (1.0 + 1e-12),
        0.5 * (root + b + c),
        b + c,
    )


# The far tails determine the relative tolerance: the rounding error of the density's exponent causes a larger relative
# error in the value there.
MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(
            cdf_minus_its_value_at_the_root_in_mpmath, MPMATH_CDF_DIFFERENCES[distribution], upper_end_of
        ),
        c_values=functools.partial(c_values, upper_end_of),
        x_values_at_each_c=x_values,
        rel_tolerance=1e-11,
        abs_tolerance=1e-300,
    )
    for formula_number, (distribution, upper_end_of) in DISTRIBUTIONS.items()
)
