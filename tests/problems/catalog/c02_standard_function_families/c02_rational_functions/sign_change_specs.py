"""This module holds the data for checking the sign of the rational functions next to their root."""

import math

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
)


def roots_to_check(problem, c):
    """Return the root ``r + c``, left of which the function has the sign that it has at the lower bound."""
    sign_at_a = math.copysign(1.0, problem.xc_fun(problem.a, 0.0))
    return (RootToCheck(x=problem.id.param_values[0] + c, sign_right_of_root=-sign_at_a),)


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 2.0**-30),
        roots_to_check=roots_to_check,
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    )
    # These are the serpentine curve and Runge's function.
    for formula_number in ((2, 2, 3), (2, 2, 4))
)
