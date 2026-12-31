"""This module holds the data for checking the sign of the Lambert W function next to its root."""

import math

import mpmath

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_ulps_from_root


def roots_to_check_of_lambert_w_function(problem, c):
    """Return the root ``v*exp(v)`` with ``v = d - 1 - c``.

    The function rises through the root on the main branch, for ``d > 0``, and falls through it on the 2nd branch.
    The formula takes the float nearest to -1/e as the start of the branches, which moves its root by less than 1 float.
    """
    d, _ = problem.id.param_values
    with mpmath.workdps(40):
        v = mpmath.mpf(d - c) - 1
        root = float(v * mpmath.exp(v))
    return (RootToCheck(x=root, sign_right_of_root=math.copysign(1.0, d)),)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 4, 6),
        c_values=lambda problem: (0.0, 0.1 * problem.id.param_values[0]),
        roots_to_check=roots_to_check_of_lambert_w_function,
        x_value_pairs_around_root=x_value_pairs_at_ulps_from_root(4),
    ),
)
