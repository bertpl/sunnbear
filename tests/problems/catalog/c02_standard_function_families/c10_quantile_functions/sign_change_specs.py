"""This module holds the data for checking the sign of the quantile functions next to their root."""

from scipy.optimize import bisect

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec

from .mpmath_comparison_specs import MPMATH_QUANTILE_FUNCTIONS


def roots_to_check(problem, c):
    """Return the root that bisection finds."""
    root = bisect(problem.xc_fun, problem.a, problem.b, args=(c,), xtol=2.0**-60)
    return (RootToCheck(x=root, sign_right_of_root=1.0),)


def x_value_pairs(problem, root):
    """Return the pair at 2^-44 of the interval's width from the root, or at a bound if that is closer."""
    distance = (problem.b - problem.a) * 2.0**-44
    return ((max(problem.a, root.x - distance), min(problem.b, root.x + distance)),)


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 2.0**-30),
        roots_to_check=roots_to_check,
        x_value_pairs_around_root=x_value_pairs,
    )
    for formula_number in MPMATH_QUANTILE_FUNCTIONS
)
