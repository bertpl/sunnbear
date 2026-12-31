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
    """Return whether the test problem passes validation's check of its interval's bound-to-width ratio.

    Where ``d`` is 0, the root is a zero of ``J_nu``. The float64 value of that zero in
    `bessel_function_zeros_and_extrema` has an error of up to half the spacing of the floats. The limit on the ratio
    ensures that the x-values at which the spec checks the sign lie more than 2 such spacings from the root.
    """
    return not exceeds_max_valid_interval_bound_to_width_ratio(problem.a, problem.b)


def roots_to_check_of_bessel_function_j(problem, c):
    """Return the root, left of which the function has the sign that it has at the lower bound."""
    root_at_c_0 = root_of_bessel_function_j_at_c_0(*problem.id.param_values[:3])
    return (RootToCheck.with_sign_left_of_root_from_lower_bound(problem, x=root_at_c_0 + c),)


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
        # Where the root is not a zero of ``J_nu``, ``J_nu(r + offset)`` and ``J_nu(r)`` differ by about
        # ``J_nu'(r)*offset``, with ``r`` the root and ``offset`` the offset from it, so subtracting their float64
        # values would give rounding noise on a band around the root.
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
