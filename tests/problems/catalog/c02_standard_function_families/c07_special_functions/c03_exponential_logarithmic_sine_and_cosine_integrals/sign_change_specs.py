"""This module holds the data for checking the sign of the exponential, logarithmic, sine and cosine integrals next to
their root."""

import math

import mpmath

from tests.problems.helpers.sign_change import (
    RootToCheck,
    SignChangeSpec,
    x_value_pairs_at_fraction_of_width_from_root,
    x_value_pairs_at_ulps_from_root,
)

from .mpmath_comparison_specs import (
    root_of_exponential_integral_ei_at_c_0,
    sine_integral_in_mpmath,
)


def roots_to_check_of_exponential_integral_ei(problem, c):
    """Return the root, left of which the function has the sign that it has at the lower bound."""
    w, r, _, _ = problem.id.param_values
    return (
        RootToCheck.with_sign_left_of_root_from_lower_bound(
            problem, x=root_of_exponential_integral_ei_at_c_0(w, r) * math.exp(c)
        ),
    )


def c_values_of_logarithmic_integral_li(problem):
    """Return 0, and plus and minus a quarter of the distance from the root to the lower bound."""
    d, d1, _ = problem.id.param_values
    return 0.0, 0.25 * (d - d1), -0.25 * (d - d1)


def roots_to_check_of_logarithmic_integral_li(problem, c):
    """Return the root ``1 + d + c``."""
    return (RootToCheck(x=1.0 + (problem.id.param_values[0] + c), sign_right_of_root=1.0),)


def roots_to_check_of_sine_integral(problem, c):
    """Return the root of ``Si(x - c) - (pi/2 + d)`` on the first rise of ``Si``, between 0 and its first crest."""
    n, d = problem.id.param_values
    with mpmath.workdps(30):
        root_at_c_0 = mpmath.findroot(
            lambda x: sine_integral_in_mpmath(x, 0.0, n, d), (0.0, mpmath.pi), solver="anderson"
        )
        return (RootToCheck(x=float(root_at_c_0 + c), sign_right_of_root=1.0),)


def roots_to_check_of_cosine_integral(problem, c):
    """Return the first root of ``Ci(x*exp(-c/n))``."""
    n, _ = problem.id.param_values
    with mpmath.workdps(30):
        root = float(mpmath.findroot(mpmath.ci, 0.6165) * mpmath.exp(mpmath.mpf(c) / n))
    return (RootToCheck(x=root, sign_right_of_root=1.0),)


def c_values_of_exponential_integral_e_n(problem):
    """Return 0, and plus and minus a quarter of ``r``, the root at ``c = 0``."""
    r = problem.id.param_values[1]
    return 0.0, 0.25 * r, -0.25 * r


def roots_to_check_of_exponential_integral_e_n(problem, c):
    """Return the root ``r + c``."""
    return (RootToCheck(x=problem.id.param_values[1] + c, sign_right_of_root=-1.0),)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 7, 3, 1),
        c_values=(0.0, 2.0**-30),
        roots_to_check=roots_to_check_of_exponential_integral_ei,
        # With ``r`` the root and ``offset`` the offset from it, ``Ei(r + offset)`` and ``Ei(r)`` differ by little:
        #
        # - about ``Ei(r)*offset`` for a root far left of 0, where ``Ei`` approaches 0;
        # - about ``offset/r`` for a root next to the singularity of ``Ei`` at 0.
        #
        # Subtracting their float64 values would give rounding noise on a band around the root.
        #
        # Far from 0, a fraction of a narrow interval's width can be less than the spacing of the floats at the root.
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(min_ulps=2),
    ),
    # The spec leaves out the floats directly next to the root, where rounding in the root and in the function can
    # decide the sign.
    SignChangeSpec(
        formula_number=(2, 7, 3, 2),
        c_values=c_values_of_logarithmic_integral_li,
        roots_to_check=roots_to_check_of_logarithmic_integral_li,
        x_value_pairs_around_root=x_value_pairs_at_ulps_from_root(2),
    ),
    SignChangeSpec(
        formula_number=(2, 7, 3, 3),
        c_values=(0.0, 0.1, -0.05),
        roots_to_check=roots_to_check_of_sine_integral,
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    ),
    SignChangeSpec(
        formula_number=(2, 7, 3, 4),
        c_values=(0.0, 0.1, -0.05),
        roots_to_check=roots_to_check_of_cosine_integral,
        x_value_pairs_around_root=x_value_pairs_at_fraction_of_width_from_root(),
    ),
    SignChangeSpec(
        formula_number=(2, 7, 3, 5),
        c_values=c_values_of_exponential_integral_e_n,
        roots_to_check=roots_to_check_of_exponential_integral_e_n,
        x_value_pairs_around_root=x_value_pairs_at_ulps_from_root(2),
    ),
)
