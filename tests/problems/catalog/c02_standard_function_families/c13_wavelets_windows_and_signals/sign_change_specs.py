"""This module holds the data for checking the sign of the Tukey window and the Ricker wavelet next to their root, at
``c = 0``."""

import mpmath

from tests.problems.helpers.sign_change import RootToCheck, SignChangeSpec, x_value_pairs_at_floats_from_root

MPMATH_DIGITS = 50


def roots_to_check_of_tukey_window(problem, _c):
    """Return the root on the falling side of the window."""
    alpha, d, _ = problem.id.param_values
    with mpmath.workdps(MPMATH_DIGITS):
        root = float(mpmath.mpf(1) / 2 - alpha * mpmath.asin(mpmath.sqrt(d)) / mpmath.pi)
    return (RootToCheck(x=root, sign_right_of_root=-1.0),)


def roots_to_check_of_ricker_wavelet(problem, _c):
    """Return the root, which follows from the Lambert W function: from its main branch for a root before the bottom of
    the dip, and from its 2nd branch for a root after it."""
    d = problem.id.param_values[0]
    if d >= 0.0:
        branch, sign_right_of_root = 0, -1.0
    else:
        branch, sign_right_of_root = -1, 1.0
    with mpmath.workdps(MPMATH_DIGITS):
        # with v = (1 - u^2)/2, the equation (1 - u^2)*exp(-u^2/2) = d is v*exp(v) = d*exp(1/2)/2
        v = mpmath.lambertw(d * mpmath.exp(mpmath.mpf(1) / 2) / 2, branch).real
        root = float(mpmath.sqrt(1 - 2 * v))
    return (RootToCheck(x=root, sign_right_of_root=sign_right_of_root),)


SIGN_CHANGE_SPECS = (
    SignChangeSpec(
        formula_number=(2, 13, 1),
        c_values=(0.0,),
        roots_to_check=roots_to_check_of_tukey_window,
        x_value_pairs_around_root=x_value_pairs_at_floats_from_root(4),
    ),
    SignChangeSpec(
        formula_number=(2, 13, 5),
        c_values=(0.0,),
        roots_to_check=roots_to_check_of_ricker_wavelet,
        x_value_pairs_around_root=lambda _problem, root: ((root.x * (1.0 - 1e-14), root.x * (1.0 + 1e-14)),),
    ),
)
