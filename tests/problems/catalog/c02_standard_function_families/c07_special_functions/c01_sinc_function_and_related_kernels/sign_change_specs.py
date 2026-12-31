"""This module holds the data for checking the sign of the sinc function and the Lanczos kernel next to their root."""

import math

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
    x_value_pairs_at_ulps_from_root,
)

from .mpmath_comparison_specs import root_of_lanczos_kernel_at_c_0


def roots_to_check_of_sinc_function(problem, c):
    """Return the root ``n + d + c``, left of which the function has the sign that it has at the lower bound.

    Next to a root close to the maximum at 0, the 2 values of ``sinc`` differ by about ``pi^2*d*offset/3``, with
    ``offset`` the offset from the root, so a plain difference of the 2 float64 values would be 0 on a band around the
    root that is wider than the distance to the x-values that are checked.
    """
    n, d = problem.id.param_values
    sign_at_a = math.copysign(1.0, problem.xc_fun(problem.a, 0.0))
    return (RootToCheck(x=n + d + c, sign_right_of_root=-sign_at_a),)


def roots_to_check_of_lanczos_kernel(problem, c):
    """Return the root of the tuple, moved by ``c``."""
    n, r, _ = problem.id.param_values
    return (RootToCheck(x=root_of_lanczos_kernel_at_c_0(n, r) + c, sign_right_of_root=None),)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 7, 1, 1),
        c_values=(0.0, 2.0**-30),
        roots_to_check=roots_to_check_of_sinc_function,
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    ),
    SignChangeSpec(
        formula_number=(2, 7, 1, 4),
        c_values=(0.0, 2.0**-30, -(2.0**-30)),
        roots_to_check=roots_to_check_of_lanczos_kernel,
        x_value_pairs_around_root=x_value_pairs_at_ulps_from_root(2),
    ),
)
