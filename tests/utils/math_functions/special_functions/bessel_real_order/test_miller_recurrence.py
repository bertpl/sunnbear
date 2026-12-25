"""Miller's backward recurrence keeps its values finite and proportional to the Bessel function of the 1st kind."""

import math

import mpmath

from sunnbear._core.utils.math_functions.special_functions.bessel_real_order.miller_recurrence import (
    miller_backward_recurrence,
)

_MPMATH_DIGITS = 60


def test_miller_backward_recurrence_scales_its_values_before_they_overflow():
    """From a start order far above ``x``, where the values of Miller's recurrence would overflow float64, the scaled
    values stay finite and keep the ratios ``J_k(x)/J_0(x)`` of mpmath."""
    # --- arrange ----------------------
    v = 0.0
    x = 1.0
    start_order = 300

    # --- act --------------------------
    f_hi, f_lo = miller_backward_recurrence(v, x, start_order)

    # --- assert -----------------------
    assert all(math.isfinite(value) for value in f_hi)
    with mpmath.workdps(_MPMATH_DIGITS):
        for k in (1, 2, 5):
            ratio = (mpmath.mpf(f_hi[k]) + mpmath.mpf(f_lo[k])) / (mpmath.mpf(f_hi[0]) + mpmath.mpf(f_lo[0]))
            exact = mpmath.besselj(k, x) / mpmath.besselj(0, x)
            assert abs(ratio - exact) <= 1e-25 * abs(exact), k
