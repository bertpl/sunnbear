"""This module holds the data for checking the sign of the incomplete elliptic integrals next to their root.

On a flat point of the integral of the 2nd kind, ``E(r + offset)`` and ``E(r)`` differ by only about
``sqrt(m1)*offset``, with ``r`` the root, ``offset`` the offset from it, and ``m1`` the complementary parameter of the
integral. Subtracting their float64 values would therefore give rounding noise on a band around the root.
"""

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
)

from .mpmath_comparison_specs import root_of_incomplete_integral


def roots_to_check(problem, c):
    """Return the root of the test problem."""
    return (RootToCheck(x=root_of_incomplete_integral(problem, c), sign_right_of_root=1.0),)


SIGN_CHANGE_SPECS = tuple(
    SignChangeSpec(
        formula_number=formula_number,
        c_values=(0.0, 2.0**-30),
        roots_to_check=roots_to_check,
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    )
    for formula_number in ((2, 7, 9, 1), (2, 7, 9, 2), (2, 7, 9, 5))
)
