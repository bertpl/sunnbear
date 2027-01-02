"""This module holds the data for comparing the cosine and the secant with mpmath."""

import math

import mpmath

from sunnbear._core.problems.catalog.c02_standard_function_families.c05_trigonometric_functions.f05_secant import (
    smallest_positive_root_of_secant_minus_level,
)
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.shifted_or_stretched_position import mpmath_position_shifted_or_stretched_about_upper_bound


# ==================================================================================================
#  Cosine
# ==================================================================================================
def cosine_in_mpmath(x, c, d):
    """Return ``cos(pi*u/2) - cos(pi*d/2)`` with ``u = x*exp(-c)``."""
    with mpmath.workdps(60):
        half_pi = mpmath.pi / 2
        return mpmath.cos(half_pi * mpmath.mpf(x) * mpmath.exp(-mpmath.mpf(c))) - mpmath.cos(half_pi * mpmath.mpf(d))


def x_values_of_cosine(problem, c):
    """Return x-values around the root, whose distance from 0 can be extremely small, and the upper bound."""
    [d] = problem.id.param_values
    root = d * math.exp(c)
    return 0.5 * root, root * (1.0 - 1e-6), root * (1.0 + 1e-6), 1.5 * root, problem.b


# ==================================================================================================
#  Secant
# ==================================================================================================
def secant_in_mpmath(x, c, _n, d, _d2):
    """Return ``sec(u) - sec(r)``, with ``u`` the shifted or stretched ``x``, and ``r`` the root as the formula rounds
    it.

    For a large ``d``, that rounding changes the level ``1 + d`` by up to about ``10^-8`` of its value, so ``1 + d``
    itself would be a less precise reference than ``sec(r)``.
    """
    with mpmath.workdps(50):
        r = mpmath.mpf(smallest_positive_root_of_secant_minus_level(d))
        # for a negative c, the secant is stretched about its pole at pi/2
        u = mpmath_position_shifted_or_stretched_about_upper_bound(x, c, r, mpmath.pi / 2)
        return mpmath.sec(u) - mpmath.sec(r)


def x_values_of_secant(problem, c):
    """Return x-values from the bottom of the valley around ``x = 0`` to the upper bound."""
    root = smallest_positive_root_of_secant_minus_level(problem.id.param_values[1]) + c
    return 0.0, 0.5 * root, root * (1.0 - 1e-9), root * (1.0 + 1e-9), 0.5 * (root + problem.b), problem.b


# ==================================================================================================
#  Specs
# ==================================================================================================
MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 5, 2),
        mpmath_function=cosine_in_mpmath,
        x_values_at_each_c=x_values_of_cosine,
    ),
    MpmathComparisonSpec(
        formula_number=(2, 5, 5),
        mpmath_function=secant_in_mpmath,
        x_values_at_each_c=x_values_of_secant,
    ),
)
