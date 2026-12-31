"""This module holds the data for comparing the Airy functions and Scorer's functions with mpmath, at ``c = 0``."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_at_fractions_from_a_to_b

X_OF_MAXIMUM_OF_AI = -1.018792971647471
X_OF_MAXIMUM_OF_GI = 0.609075417073051


def function_minus_level_in_mpmath(function, x, _c, _n, r_or_d, _b, *, origin_of_d=0.0):
    """Return ``function(x) - function(r)`` with ``r = origin_of_d + r_or_d``, or ``function(x)`` if `r_or_d` is 0.

    The result is the formula at ``c = 0``. `origin_of_d` is the x from which the formula measures its parameter ``d``.
    For a formula with the parameter ``r``, it is 0.
    """
    with mpmath.workdps(50):
        if r_or_d == 0.0:
            return function(mpmath.mpf(x))
        else:
            return function(mpmath.mpf(x)) - function(mpmath.mpf(origin_of_d + r_or_d))


def scorer_function_hi_in_mpmath(x, _c, r, *_):
    """Return ``Hi(x) - Hi(r)``, the formula at ``c = 0``."""
    with mpmath.workdps(50):
        return mpmath.scorerhi(mpmath.mpf(x)) - mpmath.scorerhi(mpmath.mpf(r))


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=mpmath_function,
        c_values=(0.0,),
        x_values_at_each_c=x_values_at_fractions_from_a_to_b(0.0, 1e-9, 0.003, 0.21, 0.5, 0.77, 0.999, 1.0),
        rel_tolerance=1e-11,
    )
    for formula_number, mpmath_function in (
        (
            (2, 7, 5, 1),
            functools.partial(function_minus_level_in_mpmath, mpmath.airyai, origin_of_d=X_OF_MAXIMUM_OF_AI),
        ),
        ((2, 7, 5, 2), functools.partial(function_minus_level_in_mpmath, mpmath.airybi)),
        (
            (2, 7, 5, 3),
            functools.partial(function_minus_level_in_mpmath, functools.partial(mpmath.airyai, derivative=1)),
        ),
        (
            (2, 7, 5, 4),
            functools.partial(function_minus_level_in_mpmath, functools.partial(mpmath.airybi, derivative=1)),
        ),
        (
            (2, 7, 5, 5),
            functools.partial(function_minus_level_in_mpmath, mpmath.scorergi, origin_of_d=X_OF_MAXIMUM_OF_GI),
        ),
        ((2, 7, 5, 6), scorer_function_hi_in_mpmath),
    )
)
