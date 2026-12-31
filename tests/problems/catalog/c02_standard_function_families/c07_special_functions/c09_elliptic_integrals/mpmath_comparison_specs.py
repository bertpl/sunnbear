"""This module holds the data for comparing the elliptic integrals with mpmath."""

import math

import mpmath

from tests.problems.helpers.mpmath_comparison import (
    MpmathComparisonSpec,
    x_values_close_to_root_at_fraction_of_width,
    x_values_from_bounds_to_root,
)
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position


# ==================================================================================================
#  Incomplete elliptic integrals, at c = 0
# ==================================================================================================
def root_of_incomplete_integral_at_c_0(n, d):
    """Return the root at ``c = 0``, at a signed distance ``d`` from ``n*pi/2``."""
    return 0.5 * math.pi * n + d


def incomplete_integral_minus_its_value_at_the_root(integral, x, n, d):
    """Return ``integral(x) - integral(r)``, with ``r`` the root at ``c = 0``.

    The integrals take the parameter ``m = 1 - m1``, which needs 300 digits to hold an ``m1`` of 1e-300. Values of the
    integral of the 3rd kind reach about 1e33, and subtracting 2 of them cancels up to about 50 more digits.
    """
    with mpmath.workdps(400):
        return integral(mpmath.mpf(x)) - integral(mpmath.mpf(root_of_incomplete_integral_at_c_0(n, d)))


def incomplete_integral_of_the_1st_kind_in_mpmath(x, _c, m1, n, d, *_):
    """Return ``F(x, m) - F(r, m)``, the formula at ``c = 0``."""
    return incomplete_integral_minus_its_value_at_the_root(lambda phi: mpmath.ellipf(phi, 1 - mpmath.mpf(m1)), x, n, d)


def incomplete_integral_of_the_2nd_kind_in_mpmath(x, _c, m1, n, d, *_):
    """Return ``E(x, m) - E(r, m)``, the formula at ``c = 0``."""
    return incomplete_integral_minus_its_value_at_the_root(lambda phi: mpmath.ellipe(phi, 1 - mpmath.mpf(m1)), x, n, d)


def incomplete_integral_of_the_3rd_kind_in_mpmath(x, _c, k, m1, n1, d, *_):
    """Return ``Pi(n, x, m) - Pi(n, r, m)``, the formula at ``c = 0``."""
    return incomplete_integral_minus_its_value_at_the_root(
        lambda phi: mpmath.ellippi(1 - mpmath.mpf(n1), phi, 1 - mpmath.mpf(m1)), x, k, d
    )


def root_of_incomplete_integral(problem, c):
    """Return the root ``n*pi/2 + d + c``, where the formula of the 3rd kind calls its parameter ``k``, not ``n``."""
    params = dict(zip(problem.id.param_names, problem.id.param_values, strict=True))
    if "n" in params:
        n = params["n"]
    else:
        n = params["k"]
    return root_of_incomplete_integral_at_c_0(n, params["d"]) + c


# ==================================================================================================
#  Complete elliptic integrals
# ==================================================================================================
def complete_integral_minus_its_value_at_the_root(integral, x, c, d):
    """Return ``integral(y) - integral(1 - d)``.

    ``1 - y`` is ``1 - x``, shifted by ``-c`` or stretched about 0.
    """
    with mpmath.workdps(60):
        m1 = mpmath_shifted_or_stretched_position(1 - mpmath.mpf(x), -c, d, math.inf)
        return integral(1 - m1) - integral(1 - mpmath.mpf(d))


def complete_integral_of_the_1st_kind_in_mpmath(x, c, d, *_):
    """Return ``K(y) - K(1 - d)``."""
    return complete_integral_minus_its_value_at_the_root(mpmath.ellipk, x, c, d)


def complete_integral_of_the_2nd_kind_in_mpmath(x, c, d, *_):
    """Return ``E(y) - E(1 - d)``."""
    return complete_integral_minus_its_value_at_the_root(mpmath.ellipe, x, c, d)


def complete_integral_of_the_3rd_kind_in_mpmath(x, c, n1, d, *_):
    """Return ``Pi(1 - n1, y) - Pi(1 - n1, 1 - d)``."""
    return complete_integral_minus_its_value_at_the_root(lambda m: mpmath.ellippi(1 - mpmath.mpf(n1), m), x, c, d)


def d_of_complete_integral(problem):
    """Return the parameter ``d``, the distance from the root to 1 at ``c = 0``."""
    return problem.id.param_values[problem.id.param_names.index("d")]


def c_values_of_complete_integral(problem):
    """Return values of ``c`` as fractions of ``d``: 0, one that shifts ``x``, and one that stretches it."""
    d = d_of_complete_integral(problem)
    return 0.0, 0.25 * d, -0.25 * d


def x_values_of_complete_integral(problem, c):
    """Return the bounds, and the x-value halfway between each of them and the root."""
    a, b, root = problem.a, problem.b, 1.0 - d_of_complete_integral(problem) + c
    return a, 0.5 * (a + root), 0.5 * (root + b), b


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    *(
        MpmathComparisonSpec(
            formula_number=formula_number,
            mpmath_function=mpmath_function,
            c_values=(0.0,),
            x_values_at_each_c=x_values_from_bounds_to_root(
                root_of_incomplete_integral,
                x_values_close_to_root=x_values_close_to_root_at_fraction_of_width(1e-6),
            ),
            rel_tolerance=1e-12,
        )
        for formula_number, mpmath_function in (
            ((2, 7, 9, 1), incomplete_integral_of_the_1st_kind_in_mpmath),
            ((2, 7, 9, 2), incomplete_integral_of_the_2nd_kind_in_mpmath),
            ((2, 7, 9, 5), incomplete_integral_of_the_3rd_kind_in_mpmath),
        )
    ),
    *(
        MpmathComparisonSpec(
            formula_number=formula_number,
            mpmath_function=mpmath_function,
            c_values=c_values_of_complete_integral,
            x_values_at_each_c=x_values_of_complete_integral,
            rel_tolerance=1e-12,
        )
        for formula_number, mpmath_function in (
            ((2, 7, 9, 3), complete_integral_of_the_1st_kind_in_mpmath),
            ((2, 7, 9, 4), complete_integral_of_the_2nd_kind_in_mpmath),
            ((2, 7, 9, 6), complete_integral_of_the_3rd_kind_in_mpmath),
        )
    ),
)
