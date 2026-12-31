"""This module holds the data for comparing the zeta, eta and Hardy Z-functions with mpmath."""

import mpmath

from sunnbear._core.problems.core import CRange
from tests.problems.helpers.c_range import c_range_or_rejection_reason
from tests.problems.helpers.mpmath_comparison import (
    MpmathComparisonSpec,
    x_values_at_fractions_from_a_to_b,
    x_values_from_bounds_to_root,
)

from .helpers import mpmath_shifted_or_stretched_argument


# ==================================================================================================
#  Riemann zeta function
# ==================================================================================================
def riemann_zeta_function_in_mpmath(x, c, x0, d, *_):
    """Return ``zeta(x - c)``, or for ``x0 = 1``, ``zeta(u) - zeta(1 + d)`` with ``u`` the shifted or stretched
    ``x``."""
    # On the flat tail, zeta - 1 falls to about 2^-431. mpmath's error of zeta is an absolute one, so such a small value
    # needs about 130 more digits.
    with mpmath.workdps(200):
        if x0 == 1.0:
            return mpmath.zeta(mpmath_shifted_or_stretched_argument(x, c, d)) - mpmath.zeta(1 + mpmath.mpf(d))
        else:
            return mpmath.zeta(mpmath.mpf(x) - mpmath.mpf(c))


def c_values_of_riemann_zeta_function(problem):
    """Return 0, and a quarter of the lowest and of the highest ``c`` in the c-range."""
    c_range = c_range_or_rejection_reason(problem)
    assert isinstance(c_range, CRange), problem.id
    return 0.25 * c_range.c_min, 0.0, 0.25 * c_range.c_max


def x_values_of_riemann_zeta_function(problem, c):
    """Return the bounds, and x-values between the root and each bound."""
    x0, d, _, _ = problem.id.param_values
    a, b, root = problem.a, problem.b, x0 + d + c
    fractions = (2.0**-20, 0.37, 0.83)
    return a, b, *(root + fraction * (bound - root) for bound in (a, b) for fraction in fractions)


# ==================================================================================================
#  Hurwitz zeta function
# ==================================================================================================
def hurwitz_zeta_function_in_mpmath(x, c, q, d, *_):
    """Return ``zeta(u, q) - zeta(1 + d, q)``, with ``u`` the shifted or stretched ``x``."""
    # On the flat tail, zeta falls to about 1e-150. mpmath's error of zeta is an absolute one, so such a small value
    # needs about 150 more digits.
    with mpmath.workdps(180):
        u = mpmath_shifted_or_stretched_argument(x, c, d)
        return mpmath.zeta(u, q) - mpmath.zeta(1 + mpmath.mpf(d), q)


def c_values_of_hurwitz_zeta_function(problem):
    """Return values of ``c`` that move the root by a quarter of its distance to the nearer bound."""
    _, d, d1, d2 = problem.id.param_values
    distance = min(d - d1, d2 - d)
    return 0.0, 0.25 * distance, -0.25 * distance


# ==================================================================================================
#  Dirichlet eta function and Hardy Z-function
# ==================================================================================================
def dirichlet_eta_function_in_mpmath(x, c, r, *_):
    """Return ``eta(x - c) - eta(r)``."""
    # eta(512) differs from its limit 1 only from the 155th digit on
    with mpmath.workdps(200):
        return mpmath.altzeta(mpmath.mpf(x) - c) - mpmath.altzeta(mpmath.mpf(r))


def hardy_z_function_in_mpmath(x, c, t0, _a, _b, d):
    """Return ``Z(t0 + x - c) - d``."""
    with mpmath.workdps(40):
        return mpmath.siegelz(mpmath.mpf(t0) + mpmath.mpf(x) - mpmath.mpf(c)) - mpmath.mpf(d)


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 7, 13, 1),
        mpmath_function=riemann_zeta_function_in_mpmath,
        c_values=c_values_of_riemann_zeta_function,
        x_values_at_each_c=x_values_of_riemann_zeta_function,
        rel_tolerance=1e-12,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 7, 13, 4),
        mpmath_function=hurwitz_zeta_function_in_mpmath,
        c_values=c_values_of_hurwitz_zeta_function,
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, c: 1.0 + (problem.id.param_values[1] + c),
            x_values_close_to_root=lambda problem, root: (
                root - 2.0**-20 * (root - problem.a),
                root + 2.0**-20 * (problem.b - root),
            ),
        ),
        rel_tolerance=1e-12,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 7, 13, 5),
        mpmath_function=dirichlet_eta_function_in_mpmath,
        c_values=(0.0, 2.0**-22, -(2.0**-22)),
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 1e-9, 0.003, 0.21, 0.45, 0.77, 0.999, 1.0),
        rel_tolerance=1e-11,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 7, 13, 6),
        mpmath_function=hardy_z_function_in_mpmath,
        c_values=(0.0, -0.3),
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 0.003, 1.0),
        abs_tolerance=1e-14,
    ),
)
