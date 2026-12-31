"""This module holds the data for comparing the exponential and logarithmic functions with mpmath."""

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


def binary_entropy_function_in_mpmath(x, c, d, _a):
    """Return ``H(y) - H(r)``, with ``r`` rounded to a float64 as in the formula."""
    with mpmath.workdps(60):
        r = mpmath.mpf(0.5 - d)
        y = mpmath_shifted_or_stretched_position(x, c, 0.5 - d, 1.0)
        entropy_at_y, entropy_at_r = (-p * mpmath.log(p) - (1 - p) * mpmath.log(1 - p) for p in (y, r))
        return entropy_at_y - entropy_at_r


def root_of_binary_entropy_function(problem, c):
    """Return the root ``r + c``."""
    return 0.5 - problem.id.param_values[0] + c


def x_values_of_binary_entropy_function(problem, c):
    """Return x-values across the interval that lie more than ``10^-3`` from the root, and the 2 x-values at a distance
    of ``10^-9`` from the root."""
    root = root_of_binary_entropy_function(problem, c)
    x_values_away_from_root = (x for x in (0.301, 0.5 * (problem.a + root), 0.5) if abs(x - root) > 1e-3)
    return *x_values_away_from_root, root - 1e-9, root + 1e-9


def rel_tolerance_of_binary_entropy_function(problem, x, c, _expected):
    """Return 1e-12 away from the root, and 1e-9 close to it.

    Close to the root, the function's values are so small that the spec's absolute tolerance is the larger one, so it
    decides there.
    """
    if abs(x - root_of_binary_entropy_function(problem, c)) > 1e-3:
        return 1e-12
    else:
        return 1e-9


MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 4, 5),
        mpmath_function=binary_entropy_function_in_mpmath,
        c_values=(0.0, 2.0**-30, -(2.0**-30)),
        x_values_at_each_c=x_values_of_binary_entropy_function,
        rel_tolerance=rel_tolerance_of_binary_entropy_function,
        abs_tolerance=1e-12,
        takes_every_test_problem=True,
    ),
)
