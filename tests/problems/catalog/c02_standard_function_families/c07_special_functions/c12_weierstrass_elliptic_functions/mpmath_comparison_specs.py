"""This module holds the data for comparing the Weierstrass functions with mpmath."""

import math

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_at_fractions_from_a_to_b
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position
from tests.utils.math_functions.special_functions.mpmath_weierstrass_elliptic_functions import (
    mpmath_weierstrass_p_difference,
    mpmath_weierstrass_sigma,
    mpmath_weierstrass_zeta,
)

MPMATH_DIGITS = 60


def argument_moved_off_poles(u):
    """Return ``u``, or the nearest even number plus 2^-60 if ``u`` lies closer than 2^-60 to that even number.

    The formulas move their argument off the poles in the same way, so the reference does too.
    """
    nearest_pole = 2 * mpmath.nint(u / 2)
    if abs(u - nearest_pole) < 2.0**-60:
        return nearest_pole + 2.0**-60
    else:
        return u


def weierstrass_elliptic_function_in_mpmath(x, c, q1, n, d, *_):
    """Return ``p(u) - p(r)``, with ``r`` a root at ``c = 0``, and ``u`` the value ``x - c``, or ``x`` stretched about
    the pole at 0 for ``n = 0`` and ``c > 0``."""
    with mpmath.workdps(MPMATH_DIGITS):
        if d > 0.0:
            r = mpmath.mpf(d)
        else:
            r = mpmath.mpf(1.0 + d)
        if n == 0.0:
            u = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
        else:
            u = mpmath.mpf(x) - c
        return mpmath_weierstrass_p_difference(argument_moved_off_poles(u), r, q1)


def weierstrass_zeta_function_in_mpmath(x, c, _n1, _n2, q1, *_):
    """Return ``zeta(x - c)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath_weierstrass_zeta(argument_moved_off_poles(mpmath.mpf(x) - c), q1)


def weierstrass_sigma_function_in_mpmath(x, c, _n1, _n2, q1, *_):
    """Return ``sigma(x - c)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        return mpmath_weierstrass_sigma(mpmath.mpf(x) - c, q1)


def rel_tolerance_of_weierstrass_sigma_function(x):
    """Return 1e-12 near 0, and the relative accuracy of `weierstrass_sigma` far from 0.

    The relative error of `weierstrass_sigma` is at most 5e-12 at ``|x| = 42``, and grows in proportion to ``x^2``, as
    the exponent of ``sigma`` does.
    """
    return max(1e-12, 5e-12 * (x / 42.0) ** 2)


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=mpmath_function,
        c_values=(0.0, 2.0**-22, -(2.0**-22)),
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 1e-9, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0),
        rel_tolerance=rel_tolerance,
    )
    for formula_number, mpmath_function, rel_tolerance in (
        ((2, 7, 12, 1), weierstrass_elliptic_function_in_mpmath, 1e-12),
        ((2, 7, 12, 2), weierstrass_zeta_function_in_mpmath, 1e-12),
        (
            (2, 7, 12, 3),
            weierstrass_sigma_function_in_mpmath,
            lambda _problem, x, _c, _expected: rel_tolerance_of_weierstrass_sigma_function(x),
        ),
    )
)
