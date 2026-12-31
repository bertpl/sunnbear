"""This module holds the data for checking the sign of the secant at the floats next to its root, at ``c = 0``."""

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
)
