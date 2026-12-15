"""The Bessel function of the first kind's formula (2.12.5.1) agrees with mpmath and keeps its precision next to its
root."""

import mpmath
import pytest

from sunnbear._core.benchmark.suites.pipeline.stages.s2_candidate_validation import MAX_BOUND_TO_WIDTH_RATIO
from sunnbear._core.problems.catalog.c02_standard_function_families.c12_special_functions.c05_bessel_functions import (
    bessel_function_zeros_and_extrema,
)
from sunnbear._core.problems.core import FormulaRegistry

_FORMULA_NUMBER = (2, 12, 5, 1)
_BESSEL_J_ZEROS = bessel_function_zeros_and_extrema.BESSEL_J_ZEROS
_BESSEL_J_EXTREMA = bessel_function_zeros_and_extrema.BESSEL_J_EXTREMA
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize("i_order", range(_BESSEL_J_ZEROS.shape[0]))
def test_tables_hold_the_zeros_and_extrema_of_mpmath(i_order):
    """Row ``i_order`` of each table holds the float64 values of mpmath's zeros of ``J_nu`` and of ``J_nu'``, for the
    order ``nu = i_order/4``."""
    # --- arrange ----------------------
    nu = mpmath.mpf(i_order) / 4
    indices = range(1, _BESSEL_J_ZEROS.shape[1] + 1)
    with mpmath.workdps(40):
        expected_zeros = [float(mpmath.besseljzero(nu, m)) for m in indices]
        expected_extrema = [float(mpmath.besseljzero(nu, m, derivative=1)) for m in indices]

    # --- assert -----------------------
    assert list(_BESSEL_J_ZEROS[i_order]) == expected_zeros
    assert list(_BESSEL_J_EXTREMA[i_order]) == expected_extrema


def _root(nu: float, m: float, d: float) -> float:
    """Return the root at ``c = 0`` of the candidate with the parameters `nu`, `m` and `d`."""
    return float(_BESSEL_J_ZEROS[int(4 * nu), int(m) - 1]) + d


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(c):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate that validation's bound-to-width
    check keeps is nonzero, with the same sign as at the bound on that side.

    Next to a level crossing, the 2 values of ``J_nu`` differ by about ``J_nu'(r)*u``, with ``u`` the offset from the
    root, so a plain difference of the 2 float64 values would be rounding noise on a band around the root. At a zero,
    the root lies up to half the spacing of the floats from the zero of the table; the bound-to-width check keeps
    ``2^-44`` of the width above 2 such spacings.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)
    candidates = [
        candidate
        for candidate in formula.build_all_candidates()
        if max(abs(candidate.a), abs(candidate.b)) / (candidate.b - candidate.a) <= MAX_BOUND_TO_WIDTH_RATIO
    ]

    # --- act / assert -----------------
    for candidate in candidates:
        nu, m, d, _, _ = candidate.id.param_values
        root = _root(nu, m, d) + c
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        is_positive_at_a = candidate.xc_fun(candidate.a, 0.0) > 0.0
        assert (candidate.xc_fun(root - distance, c) > 0.0) == is_positive_at_a, candidate.id
        assert (candidate.xc_fun(root + distance, c) > 0.0) != is_positive_at_a, candidate.id
        assert candidate.xc_fun(root - distance, c) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) != 0.0, candidate.id


def test_formula_agrees_with_mpmath():
    """At each recipe's first, middle and last tuple, the formula is within 1e-13 of mpmath, relatively, at x-values
    from the bounds to ``10^-6`` of the interval's width from the root."""
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)
    c = 0.0

    # --- act / assert -----------------
    for recipe in formula.recipes():
        tuples = [t for t in recipe.tuples() if formula.is_param_tuple_valid(*t)]
        for param_values in (tuples[0], tuples[len(tuples) // 2], tuples[-1]):
            nu, m, d, _, _ = param_values
            r = _root(nu, m, d)
            candidate = formula.build_candidate(param_values)
            a, b = candidate.a, candidate.b
            for x in (a, 0.5 * (a + r), r - 1e-6 * (b - a), r + 1e-6 * (b - a), 0.5 * (r + b), b):
                with mpmath.workdps(60):
                    if d == 0.0:
                        expected = float(mpmath.besselj(nu, mpmath.mpf(x) - c))
                    else:
                        expected = float(mpmath.besselj(nu, mpmath.mpf(x) - c) - mpmath.besselj(nu, mpmath.mpf(r)))
                assert candidate.xc_fun(x, c) == pytest.approx(expected, rel=1e-13, abs=0.0), (candidate.id, x)
