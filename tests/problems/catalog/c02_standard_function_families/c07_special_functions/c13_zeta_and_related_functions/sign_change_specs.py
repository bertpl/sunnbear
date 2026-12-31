"""This module holds the data for checking the sign of the zeta and eta functions and the polylogarithm next to their
root."""

import functools
import math

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_ulps_from_root

from .mpmath_comparison_specs import c_values_of_hurwitz_zeta_function

# eta is lowest at this x between its roots at -4 and -2.
X_OF_MINIMUM_BETWEEN_MINUS_4_AND_MINUS_2 = -3.0433


# ==================================================================================================
#  Riemann zeta function and polylogarithm
# ==================================================================================================
def roots_to_check_from_sign_at_a(root_at_c_0_of, problem, c):
    """Return the root, left of which the function has the sign that it has at the lower bound."""
    sign_at_a = math.copysign(1.0, problem.xc_fun(problem.a, 0.0))
    return (RootToCheck(x=root_at_c_0_of(*problem.id.param_values) + c, sign_right_of_root=-sign_at_a),)


def x_value_pairs_within_the_interval(problem, root):
    """Return the pair at 2^-44 of the interval's width from the root, or halfway to a bound if that is closer.

    On the approach of ``zeta`` to its limit 1, the 2 values of ``zeta`` differ by about ``2^-r*ln(2)*offset``, with
    ``r`` the root and ``offset`` the offset from it. A plain difference of the 2 float64 values would therefore be 0 on
    a band around the root wider than 2^-44 of the interval's width.
    """
    a, b = problem.a, problem.b
    distance = (b - a) * 2.0**-44
    return ((root.x - min(distance, 0.5 * (root.x - a)), root.x + min(distance, 0.5 * (b - root.x))),)


# ==================================================================================================
#  Hurwitz zeta function and Dirichlet eta function
# ==================================================================================================
def roots_to_check_of_hurwitz_zeta_function(problem, c):
    """Return the root ``1 + d + c``, left of which the function has the sign that it has at the lower bound."""
    sign_at_a = math.copysign(1.0, problem.xc_fun(problem.a, 0.0))
    return (RootToCheck(x=1.0 + (problem.id.param_values[1] + c), sign_right_of_root=-sign_at_a),)


def roots_to_check_of_dirichlet_eta_function(problem, c):
    """Return the root ``r + c``: ``eta`` rises there, unless ``r`` lies left of its minimum between -4 and -2.

    For a large ``r``, the 2 values of ``eta`` differ by about ``2^-r*ln(2)*distance``, which is far below the spacing
    of the floats next to 1.
    """
    r = problem.id.param_values[0]
    sign_right_of_root = math.copysign(1.0, r - X_OF_MINIMUM_BETWEEN_MINUS_4_AND_MINUS_2)
    return (RootToCheck(x=r + c, sign_right_of_root=sign_right_of_root),)


# ==================================================================================================
#  Specs
# ==================================================================================================
SIGN_CHANGE_SPECS = (
    *(
        SignChangeSpec(
            formula_number=formula_number,
            c_values=(0.0, 2.0**-32, -(2.0**-32)),
            roots_to_check=functools.partial(roots_to_check_from_sign_at_a, root_at_c_0_of),
            x_value_pairs_around_root=x_value_pairs_within_the_interval,
        )
        for formula_number, root_at_c_0_of in (
            # This entry is the Riemann zeta function.
            ((2, 7, 13, 1), lambda x0, d, *_: x0 + d),
            # This entry is the polylogarithm.
            ((2, 7, 13, 2), lambda *_: 0.0),
        )
    ),
    # The spec leaves out the floats directly next to the root, where rounding in the root and in the function can
    # decide the sign.
    SignChangeSpec(
        formula_number=(2, 7, 13, 4),
        c_values=c_values_of_hurwitz_zeta_function,
        roots_to_check=roots_to_check_of_hurwitz_zeta_function,
        x_value_pairs_around_root=x_value_pairs_at_ulps_from_root(2),
    ),
    SignChangeSpec(
        formula_number=(2, 7, 13, 5),
        c_values=(0.0, 2.0**-10, -(2.0**-10)),
        roots_to_check=roots_to_check_of_dirichlet_eta_function,
        x_value_pairs_around_root=lambda _problem, root: [
            (root.x - distance, root.x + distance) for distance in (2.0**-40, 2.0**-20)
        ],
    ),
)
