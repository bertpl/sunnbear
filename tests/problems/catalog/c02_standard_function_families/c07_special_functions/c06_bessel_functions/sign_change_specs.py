"""This module holds the data for checking the sign of the Bessel functions next to their root."""

import math

from sunnbear._core.utils.interval_bound_to_width_ratio import exceeds_max_valid_interval_bound_to_width_ratio
from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_floats_from_root,
    x_value_pairs_at_fraction_of_width_from_root,
)

from .mpmath_comparison_specs import root_of_bessel_function_j_at_c_0


def passes_bound_to_width_check(problem):
    """Return whether validation's bound-to-width check keeps the test problem.

    At a zero of ``J_nu``, the root lies up to half the spacing of the floats from the zero of the table. The check
    ensures that the distance to the x-values that are checked exceeds 2 such spacings.
    """
    return not exceeds_max_valid_interval_bound_to_width_ratio(problem.a, problem.b)


def roots_to_check_of_bessel_function_j(problem, c):
    """Return the root, left of which the function has the sign that it has at the lower bound.

    Next to a level crossing, the 2 values of ``J_nu`` differ by about ``J_nu'(r)*offset``, with ``offset`` the offset
    from the root, so a plain difference of the 2 float64 values would be rounding noise on a band around the root.
    """
    root_at_c_0 = root_of_bessel_function_j_at_c_0(*problem.id.param_values[:3])
    sign_at_a = math.copysign(1.0, problem.xc_fun(problem.a, 0.0))
    return (RootToCheck(x=root_at_c_0 + c, sign_right_of_root=-sign_at_a),)


def roots_to_check_of_modified_bessel_function(problem, _c):
    """Return the root ``r``, right of which the function has the sign that it has at the upper bound."""
    sign_at_b = math.copysign(1.0, problem.xc_fun(problem.b, 0.0))
    return (RootToCheck(x=problem.id.param_values[1], sign_right_of_root=sign_at_b, requires_zero_value=True),)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 7, 6, 1),
        c_values=(0.0, 2.0**-30),
        is_checked=passes_bound_to_width_check,
        roots_to_check=roots_to_check_of_bessel_function_j,
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    ),
    *(
        SignChangeSpec(
            formula_number=formula_number,
            c_values=(0.0,),
            roots_to_check=roots_to_check_of_modified_bessel_function,
            x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
        )
        for formula_number in ((2, 7, 6, 3), (2, 7, 6, 4))
    ),
)
