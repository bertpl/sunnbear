"""The formula of the Bessel function of the 1st kind keeps its precision next to its root, and its tables of zeros and
extrema agree with mpmath."""

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions.c06_bessel_functions import (
    bessel_function_zeros_and_extrema,
)
from sunnbear._core.problems.core import FormulaRegistry
from sunnbear._core.utils.interval_bound_to_width_ratio import exceeds_max_valid_interval_bound_to_width_ratio

_FORMULA_NUMBER = (2, 7, 6, 1)
# Bisection's 40 evaluations narrow the interval to 2^-40 of its width; the tests evaluate the formula at 1/16 of that
# distance from the root.
_LOG2_DISTANCE_FROM_ROOT = -44


@pytest.mark.parametrize("i_order", range(bessel_function_zeros_and_extrema.BESSEL_J_ZEROS.shape[0]))
def test_tables_hold_the_zeros_and_extrema_of_mpmath(i_order):
    """Row ``i_order`` of each table holds the float64 values of mpmath's zeros of ``J_nu`` and of ``J_nu'``, for the
    order ``nu = i_order/4``."""
    # --- arrange ----------------------
    nu = mpmath.mpf(i_order) / 4
    indices = range(1, bessel_function_zeros_and_extrema.BESSEL_J_ZEROS.shape[1] + 1)
    with mpmath.workdps(40):
        expected_zeros = [float(mpmath.besseljzero(nu, m)) for m in indices]
        expected_extrema = [float(mpmath.besseljzero(nu, m, derivative=1)) for m in indices]

    # --- assert -----------------------
    assert list(bessel_function_zeros_and_extrema.BESSEL_J_ZEROS[i_order]) == expected_zeros
    assert list(bessel_function_zeros_and_extrema.BESSEL_J_EXTREMA[i_order]) == expected_extrema


@pytest.mark.parametrize("c", [0.0, 2.0**-30])
def test_formula_changes_sign_next_to_its_root(c):
    """At ``2^-44`` of the interval's width on each side of its root, every candidate that validation's bound-to-width
    check keeps is nonzero, with the same sign as at the bound on that side.

    Next to a level crossing, the 2 values of ``J_nu`` differ by about ``J_nu'(r)*offset``, with ``offset`` the offset
    from the root, so a plain difference of the 2 float64 values would be rounding noise on a band around the root.

    At a zero, the root lies up to half the spacing of the floats from the zero of the table; the bound-to-width check
    ensures that ``2^-44`` of the width exceeds 2 such spacings.
    """
    # --- arrange ----------------------
    formula = FormulaRegistry.formula_from_number(_FORMULA_NUMBER)
    candidates = [
        candidate
        for candidate in formula.build_all_candidates()
        if not exceeds_max_valid_interval_bound_to_width_ratio(candidate.a, candidate.b)
    ]

    # --- act / assert -----------------
    for candidate in candidates:
        nu, m, d, _, _ = candidate.id.param_values
        root = bessel_function_zeros_and_extrema.bessel_j_zero(nu, m) + d + c
        distance = (candidate.b - candidate.a) * 2.0**_LOG2_DISTANCE_FROM_ROOT
        is_positive_at_a = candidate.xc_fun(candidate.a, 0.0) > 0.0
        assert (candidate.xc_fun(root - distance, c) > 0.0) == is_positive_at_a, candidate.id
        assert (candidate.xc_fun(root + distance, c) > 0.0) != is_positive_at_a, candidate.id
        assert candidate.xc_fun(root - distance, c) != 0.0, candidate.id
        assert candidate.xc_fun(root + distance, c) != 0.0, candidate.id
