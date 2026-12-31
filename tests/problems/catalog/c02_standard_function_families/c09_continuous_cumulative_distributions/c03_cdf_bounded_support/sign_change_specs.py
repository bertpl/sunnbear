"""This module holds the data for checking the sign of the cumulative distributions with bounded support next to their
root.

Computing ``f`` as the plain float difference of the 2 CDF values would make it exactly 0 on an interval of x around the
root, about as wide as the spacing of the floats near the CDF's value at the root divided by the density there.
"""

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root

from .mpmath_comparison_specs import DISTRIBUTIONS

SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.05, -0.07),
        roots_to_check=lambda problem, c: (RootToCheck(x=problem.id.param_values[-3] + c, sign_right_of_root=1.0),),
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(2),
    )
    for formula_number in DISTRIBUTIONS
)
