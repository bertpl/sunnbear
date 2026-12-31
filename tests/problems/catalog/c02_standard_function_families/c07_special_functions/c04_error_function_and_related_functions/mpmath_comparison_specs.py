"""This module holds the data for comparing the error function and its related functions with mpmath."""

import functools

import mpmath

from tests.problems.helpers.mpmath_comparison import MpmathComparisonSpec, x_values_from_bounds_to_root


def mpmath_dawson_function(x):
    """Return the Dawson function from mpmath's ``erfi``."""
    return mpmath.sqrt(mpmath.pi) / 2 * mpmath.exp(-x * x) * mpmath.erfi(x)


def shifted_function_minus_its_value_at_the_root_in_mpmath(function, x, c, r, *_):
    """Return ``function(x - c) - function(r)``."""
    # 150 digits, because ``1 - erf(16)`` is about 1e-113
    with mpmath.workdps(150):
        return function(mpmath.mpf(x) - mpmath.mpf(c)) - function(mpmath.mpf(r))


MPMATH_COMPARISON_SPECS = tuple(
    MpmathComparisonSpec(
        formula_number=formula_number,
        mpmath_function=functools.partial(shifted_function_minus_its_value_at_the_root_in_mpmath, function),
        c_values=(0.0, 0.01),
        x_values_at_each_c=x_values_from_bounds_to_root(
            lambda problem, c: problem.id.param_values[0] + c,
            x_values_close_to_root=lambda problem, root: (
                root - 1e-6 * (problem.b - problem.a),
                root + 1e-6 * (problem.b - problem.a),
            ),
        ),
        rel_tolerance=1e-12,
    )
    for formula_number, function in (
        ((2, 7, 4, 1), mpmath.fresnelc),
        ((2, 7, 4, 2), mpmath.fresnels),
        ((2, 7, 4, 3), mpmath.erfi),
        ((2, 7, 4, 4), mpmath_dawson_function),
        ((2, 7, 4, 5), mpmath.erf),
    )
)
