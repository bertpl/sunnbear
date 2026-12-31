"""The tables of the zeros and extrema of the Bessel function of the 1st kind agree with mpmath."""

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c07_special_functions.c06_bessel_functions import (
    bessel_function_zeros_and_extrema,
)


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
