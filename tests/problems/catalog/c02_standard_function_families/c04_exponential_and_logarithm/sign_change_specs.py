"""This module holds the data for checking the sign of the exponential function, the Gompertz function, and the equation
and the function of Lambert W next to their root."""

import math

import mpmath

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_floats_from_root,
    x_value_pairs_at_ulps_from_root,
)


def roots_to_check_at_c(_problem, c):
    """Return the root ``x = c``."""
    return (RootToCheck(x=c, sign_right_of_root=1.0, requires_zero_value=True),)


def roots_to_check_of_lambert_w_equation(problem, _c):
    """Return the root ``d - 1`` at ``c = 0``.

    For a small ``d``, the root lies next to the minimum of ``x*exp(x)``. Only at ``c = 0`` is it exactly a float: the
    formula computes the same float ``d - 1``, while for any other ``c``, it rounds ``x - d*c``.
    """
    d, _ = problem.id.param_values
    return (RootToCheck(x=d - 1.0, sign_right_of_root=1.0, requires_zero_value=True),)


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
    # This spec covers the exponential function.
    SignChangeSpec(
        formula_number=(2, 4, 1),
        c_values=(0.0, 0.05, -0.07),
        roots_to_check=roots_to_check_at_c,
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
    ),
    SignChangeSpec(
        formula_number=(2, 4, 3),
        c_values=(0.0,),
        roots_to_check=roots_to_check_of_lambert_w_equation,
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
    ),
    # This spec covers the Gompertz function. Its values of ``c`` leave out 0: next to a root at 0 the floats are
    # subnormal, and the function underflows to 0 there.
    SignChangeSpec(
        formula_number=(2, 4, 4),
        c_values=(0.05, -0.07),
        roots_to_check=roots_to_check_at_c,
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
    ),
    SignChangeSpec(
        formula_number=(2, 4, 6),
        c_values=lambda problem: (0.0, 0.1 * problem.id.param_values[0]),
        roots_to_check=roots_to_check_of_lambert_w_function,
        x_value_pairs_around_root=x_value_pairs_at_ulps_from_root(4),
    ),
)
