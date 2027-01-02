"""This module holds the data for comparing the far-edge power function with mpmath."""

import mpmath

from tests.problems.helpers.mpmath_comparison import (
    MpmathComparisonSpec,
    x_values_close_to_root_at_fraction_of_width,
    x_values_from_bounds_to_root,
)


def far_edge_power_in_mpmath(x, c, p, d):
    """Return ``(d/p)*(1 - (1 - u/d)^p)`` with ``u = x - c``."""
    with mpmath.workdps(60):
        p, d = mpmath.mpf(p), mpmath.mpf(d)
        u = mpmath.mpf(x) - mpmath.mpf(c)
        return (d / p) * (1 - (1 - u / d) ** p)


MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 3, 7),
        mpmath_function=far_edge_power_in_mpmath,
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda _problem, c: c, x_values_close_to_root=x_values_close_to_root_at_fraction_of_width(1e-9)
        ),
    ),
)
