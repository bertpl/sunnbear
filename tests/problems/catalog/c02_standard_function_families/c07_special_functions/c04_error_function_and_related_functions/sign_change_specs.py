"""This module holds the data for checking the sign of the error function and its related functions next to their
root.

With ``F`` the function of the formula, ``r`` the root and ``offset`` the offset from it, ``F(r + offset)`` and ``F(r)``
differ by about ``F'(r)*offset``, and at the triple zero of the Fresnel integral S by about ``offset^3``. Subtracting
their float64 values would give rounding noise on a band around the root.
"""

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
)


def roots_to_check(problem, c):
    """Return the root ``r + c``, left of which the function has the sign that it has at the lower bound."""
    return (RootToCheck.with_sign_left_of_root_from_lower_bound(problem, x=problem.id.param_values[0] + c),)


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 2.0**-30),
        roots_to_check=roots_to_check,
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    )
    for formula_number in ((2, 7, 4, 1), (2, 7, 4, 2), (2, 7, 4, 3), (2, 7, 4, 4), (2, 7, 4, 5))
)
