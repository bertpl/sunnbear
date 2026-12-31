"""This module holds the data for comparing the cumulative distributions on a bounded interval or on the circle with
mpmath."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.utils.math_functions.distributions.mpmath_cdf_differences import MPMATH_CDF_DIFFERENCES

# DISTRIBUTIONS maps each formula number to the prefix of its distribution in `MPMATH_CDF_DIFFERENCES`, and to its
# support's upper end at its shape parameters, or None for a distribution on the circle, which c only shifts.
DISTRIBUTIONS = {
    (2, 9, 3, 1): ("beta", lambda alpha, beta: 1.0),
    (2, 9, 3, 2): ("von_mises", None),
    (2, 9, 3, 3): ("logit_normal", lambda mu, sigma: 1.0),
    (2, 9, 3, 4): ("irwin_hall", lambda n: n),
    (2, 9, 3, 5): ("wrapped_cauchy", None),
}


def position_on_support(x, c, r, upper_end):
    """Return ``y`` in mpmath: ``x`` stretched about 0 for ``c > 0`` and about the upper end for ``c < 0``, or shifted
    for a distribution on the circle."""
    x, c, r = mpmath.mpf(x), mpmath.mpf(c), mpmath.mpf(r)
    if upper_end is None or c == 0:
        return x - c
    elif c > 0:
        return x * r / (r + c)
    else:
        e = mpmath.mpf(upper_end)
        return e - (e - x) * (e - r) / (e - r - c)


def cdf_minus_its_value_at_the_root_in_mpmath(cdf_difference, upper_end_of, x, c, *param_values):
    """Return ``F(y) - F(r)``."""
    *shape_values, r, _, _ = param_values
    upper_end = upper_end_of(*shape_values) if upper_end_of is not None else None
    with mpmath.workdps(60):
        return cdf_difference(mpmath.mpf(r), position_on_support(x, c, r, upper_end), *shape_values)


def c_values(upper_end_of, problem):
    """Return 0, and 2 values of ``c`` as fractions of the root's distance to the nearer end of the support."""
    *shape_values, r, _, _ = problem.id.param_values
    if upper_end_of is not None:
        distance = min(abs(r), upper_end_of(*shape_values) - r)
    else:
        distance = abs(r)
    return 0.0, 0.3 * distance, -0.3 * distance


def x_values(problem, c):
    """Return x-values next to the root and across the interval, which moves with ``c``."""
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


# The tolerance leaves room for the far tails, where the rounding error of the density's exponent carries over to the
# value.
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
