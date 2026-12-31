"""This module holds the data for checking the sign of the densities on a bounded interval or on the circle next to
their root.

Subtracting the 2 values of the density would make the function exactly 0 on an interval of x around the root, as wide
as about the spacing of the floats near ``r`` times ``r``'s distance from the mode.
"""

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root

from .mpmath_comparison_specs import DISTRIBUTIONS

SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.05, -0.07),
        roots_to_check=lambda problem, c: (RootToCheck(x=problem.id.param_values[-3] + c, sign_right_of_root=None),),
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(2),
    )
    for formula_number in DISTRIBUTIONS
)
