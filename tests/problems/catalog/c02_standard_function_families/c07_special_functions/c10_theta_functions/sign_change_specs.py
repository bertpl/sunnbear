"""This module holds the data for checking the sign of Jacobi's theta function 3 next to its roots."""

import math

import mpmath

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec

from .mpmath_comparison_specs import first_root_at_c_0


def roots_to_check_of_jacobi_theta_function_3(problem, c):
    """Return the first, the middle and the last root.

    The function has its crests at the multiples of pi, and is positive toward them. With ``r`` the first root, the
    roots are r, pi - r, pi + r, 2*pi - r, 2*pi + r, ..., n*pi + r, so the middle one lies left of its crest if n is
    odd.
    """
    _, n, d, _ = problem.id.param_values
    r = first_root_at_c_0(d)
    i_middle_crest, middle_side = math.ceil(0.5 * n), 1.0 - 2.0 * (n % 2.0)
    with mpmath.workdps(40):
        return [
            RootToCheck(x=float(i_crest * mpmath.pi + side * mpmath.mpf(r) + c), sign_right_of_root=-side)
            for i_crest, side in ((0.0, 1.0), (i_middle_crest, middle_side), (n, 1.0))
        ]


def x_value_pairs_of_jacobi_theta_function_3(problem, root):
    """Return 2 pairs around the root: one at 4 ulps from it, and one with an x-value halfway to the nearest crest and
    an x-value halfway to the nearest lowest point.

    Next to a lowest point, ``theta_3`` changes so slowly that subtracting 2 of its float64 values would give 0 on a
    band around the root.
    """
    r = first_root_at_c_0(problem.id.param_values[2])
    half_distance_to_crest, half_distance_to_lowest_point = 0.5 * r, 0.5 * (0.5 * math.pi - r)
    if root.sign_right_of_root > 0.0:
        distance_left_of_root, distance_right_of_root = half_distance_to_lowest_point, half_distance_to_crest
    else:
        distance_left_of_root, distance_right_of_root = half_distance_to_crest, half_distance_to_lowest_point
    four_ulps = 4.0 * math.ulp(root.x)
    return (root.x - four_ulps, root.x + four_ulps), (root.x - distance_left_of_root, root.x + distance_right_of_root)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 7, 10, 2),
        c_values=(0.0, 0.1),
        roots_to_check=roots_to_check_of_jacobi_theta_function_3,
        x_value_pairs_around_root=x_value_pairs_of_jacobi_theta_function_3,
    ),
)
