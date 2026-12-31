"""This module holds the data for checking the sign of the gamma function and its related functions next to their root.

Where a root lies close to an extremum or on a flat tail of a function, subtracting the function's float64 value at the
root from its float64 value at an x next to the root would give rounding noise.
"""

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_floats_from_root,
    x_value_pairs_at_fraction_of_width_from_root,
)

from .mpmath_comparison_specs import root_of_gamma_function_at_c_0


def spec_of_function_with_moving_root(formula_number, root_at_c_0_of, *, fraction_of_width=2.0**-44):
    """Return the spec that checks for opposite signs on both sides of the root ``r + c``, at a distance of
    `fraction_of_width` times the interval's width, or 2 ulps if that is further."""
    return SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 2.0**-30, -(2.0**-30)),
        roots_to_check=lambda problem, c: (
            RootToCheck(x=root_at_c_0_of(*problem.id.param_values) + c, sign_right_of_root=None),
        ),
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(fraction_of_width, min_ulps=2),
    )


SIGN_CHANGE_SPECS = (
    # This spec covers the gamma function.
    spec_of_function_with_moving_root((2, 7, 2, 1), lambda n, d, _width: root_of_gamma_function_at_c_0(n, d)),
    # This spec covers Stirling's approximation.
    SignChangeSpec(
        formula_number=(2, 7, 2, 2),
        c_values=(0.0,),
        roots_to_check=lambda problem, _c: (
            RootToCheck(x=problem.id.param_values[0], sign_right_of_root=1.0, requires_zero_value=True),
        ),
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
    ),
    # This spec covers the log-gamma function.
    spec_of_function_with_moving_root((2, 7, 2, 4), lambda n, _m, d, _width: root_of_gamma_function_at_c_0(n, d)),
    # This spec covers Hadamard's gamma function.
    spec_of_function_with_moving_root((2, 7, 2, 7), lambda r, _a, _b: r),
    # This spec covers the polygamma function. Its root can lie so close to a pole that a fraction of the width would
    # reach beyond the pole.
    spec_of_function_with_moving_root((2, 7, 2, 8), lambda _n, _m, r, _d, _b: r, fraction_of_width=0.0),
)
