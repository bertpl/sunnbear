"""This module holds the data for checking the sign of the functions that have the sign of ``x - c`` on the whole
interval, next to their root and far from it."""

from tests.problems.helpers.sign_change import SignChangeSpec

SIGN_CHANGE_SPECS = (
    # This spec covers the line times exponential.
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 1, 4)),
    # This spec covers the line with noise. Additive noise changes the sign many times, so test problems with it are
    # left out.
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 2, 2), is_checked=lambda problem: problem.id.param_values[1] == 0.0),
    # These specs cover "Log-scale smooth noise - multiplicative" and "Log-scale smooth noise - power".
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 2, 4)),
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 2, 5)),
    # This spec covers the line with ripples.
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 4, 1)),
    # This spec covers the line times stepped exponential.
    SignChangeSpec.for_sign_of_x_minus_c((3, 2, 7, 1)),
)
