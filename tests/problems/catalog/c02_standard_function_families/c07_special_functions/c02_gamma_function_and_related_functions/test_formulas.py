"""The gamma function's formula agrees with mpmath, and its extremum locations are the zeros of the digamma function."""

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families import c07_special_functions
from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 7, 2, 1)
_EXTREMUM_LOCATIONS = (
    c07_special_functions.c02_gamma_function_and_related_functions.extremum_locations_and_pole_offset.EXTREMUM_LOCATIONS
)


def test_extremum_locations_are_the_zeros_of_the_digamma_function():
    """Each entry of `_EXTREMUM_LOCATIONS` is the float64 nearest to a zero of the digamma function: the one on
    ``x > 0``, then 1 between each 2 poles from 0 down."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = [float(mpmath.findroot(mpmath.digamma, 1.46))] + [
            float(mpmath.findroot(mpmath.digamma, (-k + 1e-9, -k + 1 - 1e-9), solver="anderson"))
            for k in range(1, len(_EXTREMUM_LOCATIONS))
        ]

    # --- assert -----------------------
    assert list(_EXTREMUM_LOCATIONS) == expected


def test_formula_agrees_with_mpmath():
    """At each recipe's first, middle and last tuple, the formula is within 1e-12 of mpmath, relatively, plus 1e-22 of
    ``Gamma`` at the root, at x-values from the bounds to ``10^-6`` of the interval's width from the root.

    The 2nd term, 1e-22 of ``Gamma`` at the root, is the error bound of `gamma_function_difference`; it matters only
    where the root lies close to the extremum, at the interval's bound at the extremum.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)
    c = 0.0

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.check_param_tuple_validity(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            n, d, _ = param_values
            candidate = formula.build_candidate(param_values)
            root = _EXTREMUM_LOCATIONS[int(n)] + d
            a, b = candidate.a, candidate.b
            for x in (a, 0.5 * (a + root), root - 1e-6 * (b - a), root + 1e-6 * (b - a), 0.5 * (root + b), b):
                with mpmath.workdps(60):
                    expected = float(mpmath.gamma(mpmath.mpf(x) - c) - mpmath.gamma(mpmath.mpf(root)))
                    absolute_bound = 1e-22 * abs(float(mpmath.gamma(mpmath.mpf(root))))
                value = candidate.xc_fun(x, c)
                assert value == pytest.approx(expected, rel=1e-12, abs=absolute_bound), (candidate.id, x)
