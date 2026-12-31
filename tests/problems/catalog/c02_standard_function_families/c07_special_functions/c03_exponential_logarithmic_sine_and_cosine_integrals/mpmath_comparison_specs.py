"""This module holds the data for comparing the exponential, logarithmic, sine and cosine integrals with mpmath."""

import math

import mpmath

from tests.problems.helpers.mpmath_comparison import (
    MpmathComparisonSpec,
    x_values_at_fractions_from_a_to_b,
    x_values_from_bounds_to_root,
)
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


# ==================================================================================================
#  Exponential integral Ei
# ==================================================================================================
def root_of_exponential_integral_ei_at_c_0(w, r):
    """Return the root of the formula at ``c = 0``: the zero of Ei for ``w = 0``, and ``r`` for ``w = 1``."""
    if w == 0.0:
        return float(mpmath.findroot(mpmath.ei, 0.3725))
    else:
        return r


def exponential_integral_ei_in_mpmath(x, c, w, r, *_):
    """Return ``Ei(x*exp(-c)) - w*Ei(r)``, with ``exp(-c)`` rounded to a float64 as in the formula."""
    with mpmath.workdps(100):
        return mpmath.ei(mpmath.mpf(x) * mpmath.mpf(math.exp(-c))) - w * mpmath.ei(mpmath.mpf(r))


# ==================================================================================================
#  Logarithmic integral li
# ==================================================================================================
def logarithmic_integral_li_in_mpmath(x, c, d, *_):
    """Return ``li(y) - li(1 + d)``, with ``y - 1`` the shifted or stretched ``x - 1``."""
    with mpmath.workdps(60):
        y = 1 + mpmath_shifted_or_stretched_position(x - 1.0, c, d, math.inf)
        return mpmath.li(y) - mpmath.li(1 + mpmath.mpf(d))


def c_values_of_logarithmic_integral_li(problem):
    """Return values of ``c`` as fractions of the distance from the root to the lower bound."""
    d, d1, _ = problem.id.param_values
    return 0.0, 0.25 * (d - d1), -0.25 * (d - d1)


def x_values_of_logarithmic_integral_li(problem, c):
    """Return x-values from the lower bound to halfway between the root and the upper bound, computed from their
    distances to the singularity at 1."""
    d, d1, b = problem.id.param_values
    root = d + c
    distances = (d1, 0.5 * (d1 + root), root * (1.0 - 1e-9), root * (1.0 + 1e-9), 0.5 * (root + b - 1.0))
    return tuple(1.0 + distance for distance in distances)


# ==================================================================================================
#  Sine and cosine integrals
# ==================================================================================================
def sine_integral_in_mpmath(x, c, _n, d):
    """Return ``Si(x - c) - (pi/2 + d)``."""
    with mpmath.workdps(60):
        return mpmath.si(mpmath.mpf(x) - mpmath.mpf(c)) - mpmath.pi / 2 - mpmath.mpf(d)


def cosine_integral_in_mpmath(x, c, n, _a):
    """Return ``Ci(x*exp(-c/n))``."""
    with mpmath.workdps(60):
        return mpmath.ci(mpmath.mpf(x) * mpmath.exp(-mpmath.mpf(c) / n))


def abs_tolerance_of_sine_and_cosine_integral(_problem, _x, _c, expected):
    """Return 1e-14 times the size of mpmath's value, plus the effect of a relative error of 1e-15 in the shifted or
    scaled ``x``.

    That effect is at most 1e-15, because the slopes of ``Si`` and ``Ci`` are at most ``1/x``.
    """
    return 1e-15 + 1e-14 * abs(expected)


# ==================================================================================================
#  Exponential integral E_n
# ==================================================================================================
def exponential_integral_e_n_in_mpmath(x, c, n, r, *_):
    """Return ``E_n(y) - E_n(r)``, with ``y`` the shifted or stretched ``x``."""
    with mpmath.workdps(100):
        y = mpmath_shifted_or_stretched_position(x, c, r, math.inf)
        return mpmath.expint(int(n), y) - mpmath.expint(int(n), mpmath.mpf(r))


def c_values_of_exponential_integral_e_n(problem):
    """Return values of ``c`` as fractions of the root ``r`` at ``c = 0``."""
    r = problem.id.param_values[1]
    return 0.0, 0.25 * r, -0.25 * r


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 7, 3, 1),
        mpmath_function=exponential_integral_ei_in_mpmath,
        c_values=(0.0, 0.01),
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, c: root_of_exponential_integral_ei_at_c_0(*problem.id.param_values[:2]) * math.exp(c),
            x_values_close_to_root=lambda problem, root: (
                root - 1e-2 * (root - problem.a),
                root + 1e-2 * (problem.b - root),
            ),
        ),
        rel_tolerance=1e-13,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 7, 3, 2),
        mpmath_function=logarithmic_integral_li_in_mpmath,
        c_values=c_values_of_logarithmic_integral_li,
        x_values_at_each_c=x_values_of_logarithmic_integral_li,
        rel_tolerance=1e-13,
    ),
    *(
        MpmathComparisonSpec(
            formula_number=formula_number,
            mpmath_function=mpmath_function,
            c_values=(0.0, 0.1, -0.1),
            x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 0.001, 0.1, 0.5, 0.9, 1.0),
            abs_tolerance=abs_tolerance_of_sine_and_cosine_integral,
        )
        for formula_number, mpmath_function in (
            ((2, 7, 3, 3), sine_integral_in_mpmath),
            ((2, 7, 3, 4), cosine_integral_in_mpmath),
        )
    ),
    MpmathComparisonSpec(
        formula_number=(2, 7, 3, 5),
        mpmath_function=exponential_integral_e_n_in_mpmath,
        c_values=c_values_of_exponential_integral_e_n,
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, c: problem.id.param_values[1] + c,
            x_values_close_to_root=lambda _problem, root: (root * (1.0 - 1e-9), root * (1.0 + 1e-9)),
        ),
        rel_tolerance=1e-12,
    ),
)
