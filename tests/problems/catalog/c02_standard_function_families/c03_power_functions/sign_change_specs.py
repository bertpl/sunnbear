"""This module holds the data for checking the sign of the power functions next to their root, and for the far-edge
power function also far from it."""

import math

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root


def roots_to_check_of_signed_power_1(problem, c):
    """Return the root ``c/(1 + p)``."""
    p = problem.id.param_values[0]
    return (RootToCheck(x=c / (1.0 + p), sign_right_of_root=1.0, requires_zero_value=True),)


def roots_to_check_of_far_root_reciprocal_power(problem, _c):
    """Return the root ``sqrt(d)``."""
    d = problem.id.param_values[1]
    return (RootToCheck(x=math.sqrt(d), sign_right_of_root=-1.0, requires_zero_value=True),)


SIGN_CHANGE_SPECS = (
    # Next to the root, the power of `SignedPower1` can underflow to 0, so its linear term sets the sign. The values of
    # ``c`` put the root away from 0, because next to a root at 0 the linear term underflows too.
    SignChangeSpec(
        formula_number=(2, 3, 1),
        c_values=(0.3, -0.7),
        roots_to_check=roots_to_check_of_signed_power_1,
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
    ),
    # At the floats next to the root, ``(sqrt(d)/x)^p`` is within a few ulps of 1.
    SignChangeSpec(
        formula_number=(2, 3, 6),
        c_values=(0.0,),
        roots_to_check=roots_to_check_of_far_root_reciprocal_power,
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
    ),
    # This spec covers the far-edge power function.
    SignChangeSpec.for_sign_of_x_minus_c((2, 3, 7)),
)
