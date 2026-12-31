"""This module holds the data for checking the sign of the functions that have the sign of ``x - c`` on the whole
interval, next to their root and far from it."""

import numpy as np

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec

# The distances go up to 0.7, so that c + distance and c - distance stay inside [-1, 1] for each c.
DISTANCES = np.geomspace(1e-12, 0.7, 60).tolist()


def spec_of_function_with_sign_of_x_minus_c(formula_number, **kwargs):
    """Return the spec that checks for the sign of ``x - c`` on both sides of ``x = c``, and for the value 0 there."""
    return SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 0.25, -0.25),
        roots_to_check=lambda _problem, c: (RootToCheck(x=c, sign_right_of_root=1.0, requires_zero_value=True),),
        x_value_pairs_around_root=lambda _problem, root: [(root.x - d, root.x + d) for d in DISTANCES],
        **kwargs,
    )


SIGN_CHANGE_SPECS = (
    # This spec covers the line times exponential.
    spec_of_function_with_sign_of_x_minus_c((3, 2, 1, 4)),
    # This spec covers the line with noise. Additive noise changes the sign many times, so test problems with it are
    # left out.
    spec_of_function_with_sign_of_x_minus_c((3, 2, 2, 2), is_checked=lambda problem: problem.id.param_values[1] == 0.0),
    # These specs cover log-scale smooth noise in a factor and in a power.
    spec_of_function_with_sign_of_x_minus_c((3, 2, 2, 4)),
    spec_of_function_with_sign_of_x_minus_c((3, 2, 2, 5)),
    # This spec covers the line with ripples.
    spec_of_function_with_sign_of_x_minus_c((3, 2, 4, 1)),
    # This spec covers the line times stepped exponential.
    spec_of_function_with_sign_of_x_minus_c((3, 2, 7, 1)),
)
