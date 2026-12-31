"""This module holds the data for checking the sign of trigonometric function formulas at the floats next to their
root."""

from sunnbear._core.problems.catalog.c02_standard_function_families.c05_trigonometric_functions.f05_secant import (
    smallest_positive_root_of_secant_minus_level,
)
from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root


def roots_to_check_of_secant(problem, _c):
    """Return the root next to the upper bound."""
    root = smallest_positive_root_of_secant_minus_level(problem.id.param_values[1])
    return (RootToCheck(x=root, sign_right_of_root=1.0, requires_zero_value=True),)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 5, 5),
        c_values=(0.0,),
        roots_to_check=roots_to_check_of_secant,
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
    ),
    # At d = 1, the inverse tangent formula is (2/pi)*atan(x - c), so its root is x = c. Computed by adding 1 to
    # (2/pi)*atan(x - c) and subtracting d, the function could be 0 at the floats next to the root too.
    SignChangeSpec(
        formula_number=(2, 5, 7),
        c_values=(0.0, 0.3, -0.7),
        roots_to_check=lambda _problem, c: (RootToCheck(x=c, sign_right_of_root=1.0, requires_zero_value=True),),
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(1),
        is_checked=lambda problem: problem.id.param_values[1] == 1.0,
    ),
)
