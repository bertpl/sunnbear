"""This module holds the data for checking the sign of the error function and its related functions next to their
root."""

import math

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
)


def roots_to_check(problem, c):
    """Return the root ``r + c``, left of which the function has the sign that it has at the lower bound.

    Next to the root, the 2 values of ``F`` differ by about ``F'(r)*offset``, with ``offset`` the offset from the root,
    and at the triple zero of ``S`` by about ``offset^3``, so a plain difference of the 2 float64 values would be
    rounding noise on a band around the root.
    """
    sign_at_a = math.copysign(1.0, problem.xc_fun(problem.a, 0.0))
    return (RootToCheck(x=problem.id.param_values[0] + c, sign_right_of_root=-sign_at_a),)


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 2.0**-30),
        roots_to_check=roots_to_check,
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    )
    for formula_number in ((2, 7, 4, 1), (2, 7, 4, 2), (2, 7, 4, 3), (2, 7, 4, 4), (2, 7, 4, 5))
)
