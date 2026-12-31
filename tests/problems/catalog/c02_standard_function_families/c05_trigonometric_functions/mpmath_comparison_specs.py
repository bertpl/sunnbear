"""This module holds the data for comparing the trigonometric functions with mpmath."""

import math

import mpmath

from sunnbear._core.problems.catalog.c02_standard_function_families.c05_trigonometric_functions.f05_secant import (
    smallest_positive_root_of_secant_minus_level,
)
from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec
from tests.problems.helpers.shifted_or_stretched_position import mpmath_shifted_or_stretched_position

MPMATH_DIGITS = 50


def position_and_root_of_secant(x, c, d):
    """Return ``u``, which is ``x`` shifted or stretched by ``c``, and the root ``r`` as the formula rounds it.

    For a large ``d``, that rounding changes the level ``1 + d`` by up to about ``10^-8`` of its value, so ``1 + d``
    itself would be a less precise reference than ``sec(r)``.
    """
    half_pi = mpmath.pi / 2
    r = mpmath.mpf(smallest_positive_root_of_secant_minus_level(d))
    # the helper stretches about 0 for a positive c, and the secant about its pole at pi/2 for a negative c, so the
    # helper gets the distance pi/2 - x to the pole, and -c
    return half_pi - mpmath_shifted_or_stretched_position(half_pi - x, -c, half_pi - r, math.inf), r


def secant_in_mpmath(x, c, _n, d, _d2):
    """Return ``sec(u) - sec(r)``."""
    with mpmath.workdps(MPMATH_DIGITS):
        u, r = position_and_root_of_secant(x, c, d)
        return mpmath.sec(u) - mpmath.sec(r)


def x_values_of_secant(problem, c):
    """Return x-values from the bottom of the valley around ``x = 0`` to the upper bound."""
    root = smallest_positive_root_of_secant_minus_level(problem.id.param_values[1]) + c
    return 0.0, 0.5 * root, root * (1.0 - 1e-9), root * (1.0 + 1e-9), 0.5 * (root + problem.b), problem.b


def rel_tolerance_of_secant(problem, x, c, _expected):
    """Return 1e-12, plus the effect of the formula's pole at the float ``0.5*pi``, which lies 6e-17 from ``pi/2``.

    That effect grows as ``u`` or ``r`` comes closer to the pole.
    """
    with mpmath.workdps(MPMATH_DIGITS):
        u, r = position_and_root_of_secant(x, c, problem.id.param_values[1])
        return 1e-12 + 2e-16 / float(mpmath.pi / 2 - max(u, r))


MPMATH_COMPARISON_SPECS = (
    MpmathComparisonSpec(
        formula_number=(2, 5, 5),
        mpmath_function=secant_in_mpmath,
        c_values=(0.0, 2.0**-30, -(2.0**-30)),
        x_values_at_each_c=x_values_of_secant,
        rel_tolerance=rel_tolerance_of_secant,
    ),
)
