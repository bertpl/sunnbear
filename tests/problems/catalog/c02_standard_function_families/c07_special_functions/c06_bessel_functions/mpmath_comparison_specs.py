"""This module holds the data for comparing the Bessel functions with mpmath."""

import functools
import math

import mpmath

from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions.c06_bessel_functions import (
    bessel_function_zeros_and_extrema,
)
from tests.problems.helpers.mpmath_comparison import (
    MpmathComparisonSpec,
    x_values_at_fractions_from_a_to_b,
    x_values_close_to_root_at_fraction_of_width,
    x_values_from_bounds_to_root,
)
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


# ==================================================================================================
#  Bessel function of the 1st kind
# ==================================================================================================
def root_of_bessel_function_j_at_c_0(nu, m, d):
    """Return the root at ``c = 0``, at a distance ``d`` from the zero of ``J_nu`` with index ``m``."""
    return bessel_function_zeros_and_extrema.bessel_j_zero(nu, m) + d


def bessel_function_j_in_mpmath(x, c, nu, m, d, *_):
    """Return ``J_nu(x - c) - J_nu(r)``, with ``r`` the root at ``c = 0``, and without the 2nd term where ``r`` is a
    zero of ``J_nu``."""
    with mpmath.workdps(60):
        if d == 0.0:
            return mpmath.besselj(nu, mpmath.mpf(x) - c)
        else:
            r = root_of_bessel_function_j_at_c_0(nu, m, d)
            return mpmath.besselj(nu, mpmath.mpf(x) - c) - mpmath.besselj(nu, mpmath.mpf(r))


# ==================================================================================================
#  Bessel function of the 2nd kind
# ==================================================================================================
def scaled_x_of_bessel_function_y(x, c, n):
    """Return ``x*exp(-c/n)``."""
    return mpmath.mpf(x) * mpmath.exp(-mpmath.mpf(c) / n)


def bessel_function_y_in_mpmath(x, c, nu, n, _a):
    """Return ``Y_nu(x*exp(-c/n))``."""
    with mpmath.workdps(60):
        return mpmath.bessely(nu, scaled_x_of_bessel_function_y(x, c, n))


def abs_tolerance_of_bessel_function_y(problem, x, c, expected):
    """Return 1e-14 times the size of mpmath's value, plus the effect of a relative error of 1e-15 in the scaled ``x``.

    That effect covers the rounding of the scaled ``x`` to a float64, which changes the phase of ``Y_nu`` noticeably for
    a large ``x``.
    """
    nu, n, _ = problem.id.param_values
    with mpmath.workdps(60):
        scaled_x = scaled_x_of_bessel_function_y(x, c, n)
        slope = abs(mpmath.bessely(nu, scaled_x, derivative=1))
        return float(1e-15 * scaled_x * slope + 1e-14 * abs(expected))


# ==================================================================================================
#  Modified Bessel functions
# ==================================================================================================
def modified_bessel_function_in_mpmath(function, x, c, nu, r, *_):
    """Return ``function(nu, y) - function(nu, r)``, with ``y`` the shifted or stretched ``x``."""
    with mpmath.workdps(60):
        y = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
        return function(nu, y) - function(nu, mpmath.mpf(r))


def c_values_of_modified_bessel_functions(problem):
    """Return values of ``c`` as fractions of the root ``r`` at ``c = 0``."""
    r = problem.id.param_values[1]
    return 0.0, 0.25 * r, -0.25 * r


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 7, 6, 1),
        mpmath_function=bessel_function_j_in_mpmath,
        c_values=(0.0,),
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, _c: root_of_bessel_function_j_at_c_0(*problem.id.param_values[:3]),
            x_values_close_to_root=x_values_close_to_root_at_fraction_of_width(1e-6),
        ),
        rel_tolerance=1e-13,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 7, 6, 2),
        mpmath_function=bessel_function_y_in_mpmath,
        c_values=(0.0, 0.1, -0.1),
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 0.001, 0.1, 0.5, 0.9, 1.0),
        abs_tolerance=abs_tolerance_of_bessel_function_y,
    ),
    *(
        MpmathComparisonSpec(
            formula_number=formula_number,
            mpmath_function=functools.partial(modified_bessel_function_in_mpmath, function),
            c_values=c_values_of_modified_bessel_functions,
            x_values_at_each_c=x_values_from_bounds_to_root(
                lambda problem, c: problem.id.param_values[1] + c,
                x_values_close_to_root=lambda _problem, root: (root * (1.0 - 1e-9), root * (1.0 + 1e-9)),
            ),
            rel_tolerance=1e-12,
        )
        for formula_number, function in (((2, 7, 6, 3), mpmath.besseli), ((2, 7, 6, 4), mpmath.besselk))
    ),
)
