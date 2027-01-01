"""This module holds the data for checking the sign of the zeta and eta functions and the polylogarithm next to their
root."""

import functools
import math

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_ulps_from_root

# eta is lowest at this x between its roots at -4 and -2.
X_OF_MINIMUM_OF_ETA_BETWEEN_MINUS_4_AND_MINUS_2 = -3.0433


# ==================================================================================================
#  Riemann zeta function and polylogarithm
# ==================================================================================================
def roots_to_check_of_riemann_zeta_function_and_polylogarithm(root_at_c_0_of, problem, c):
    """Return the root, left of which the function has the sign that it has at the lower bound."""
    return (
        RootToCheck.with_sign_left_of_root_from_lower_bound(problem, x=root_at_c_0_of(*problem.id.param_values) + c),
    )


def x_value_pairs_within_the_interval(problem, root):
    """Return the pair at 2^-44 of the interval's width from the root, or halfway to a bound if that is closer.

    Where ``zeta`` approaches its limit 1, ``zeta(r + offset)`` and ``zeta(r)`` differ by about ``2^-r*ln(2)*offset``,
    with ``r`` the root and ``offset`` the offset from it.

    Subtracting their float64 values would therefore give 0 on a band around the root that is wider than 2^-44 of the
    interval's width.
    """
    a, b = problem.a, problem.b
    distance = (b - a) * 2.0**-44
    return ((root.x - min(distance, 0.5 * (root.x - a)), root.x + min(distance, 0.5 * (b - root.x))),)


# ==================================================================================================
#  Hurwitz zeta function and Dirichlet eta function
# ==================================================================================================
def c_values_of_hurwitz_zeta_function(problem):
    """Return values of ``c`` that move the root by a quarter of its distance to the nearer bound."""
    _, d, d1, d2 = problem.id.param_values
    distance = min(d - d1, d2 - d)
    return 0.0, 0.25 * distance, -0.25 * distance


def roots_to_check_of_hurwitz_zeta_function(problem, c):
    """Return the root ``1 + d + c``, left of which the function has the sign that it has at the lower bound."""
    return (RootToCheck.with_sign_left_of_root_from_lower_bound(problem, x=1.0 + (problem.id.param_values[1] + c)),)


def roots_to_check_of_dirichlet_eta_function(problem, c):
    """Return the root ``r + c``: ``eta`` rises there, unless ``r`` lies left of ``eta``'s minimum between -4 and -2."""
    r = problem.id.param_values[0]
    sign_right_of_root = math.copysign(1.0, r - X_OF_MINIMUM_OF_ETA_BETWEEN_MINUS_4_AND_MINUS_2)
    return (RootToCheck(x=r + c, sign_right_of_root=sign_right_of_root),)


# ==================================================================================================
#  Specs
# ==================================================================================================
SIGN_CHANGE_SPECS = (
    *(
        SignChangeSpec(
            formula_number=formula_number,
            c_values=(0.0, 2.0**-32, -(2.0**-32)),
            roots_to_check=functools.partial(roots_to_check_of_riemann_zeta_function_and_polylogarithm, root_at_c_0_of),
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
        # For a large ``r``, ``eta(r + offset)`` and ``eta(r)`` differ by about ``2^-r*ln(2)*offset``, with ``offset``
        # the offset from the root. This difference is far below the spacing of the floats next to 1, so subtracting
        # their float64 values would give 0 at these x-values.
        x_value_pairs_around_root=lambda _problem, root: [
            (root.x - distance, root.x + distance) for distance in (2.0**-40, 2.0**-20)
        ],
    ),
)
