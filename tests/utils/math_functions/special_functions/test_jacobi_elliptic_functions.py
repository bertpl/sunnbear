"""`jacobi_sn` and its quarter period agree with mpmath, also next to a zero many periods away from 0."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import jacobi_sn, jacobi_sn_quarter_period

# The values of m1 lie on both sides of 2^-60, below which `jacobi_sn` returns a tanh, and reach both ends of the range.
_VALUES_OF_M1 = [0.5, 0.1, 1e-6, 2.0**-60, 2.0**-60.1, 1e-40, 2.0**-1000]
# m = 1 - m1 needs 301 digits to hold an m1 of 2^-1000.
_MPMATH_DIGITS = 340


@pytest.mark.parametrize("m1", _VALUES_OF_M1)
def test_quarter_period_agrees_with_mpmath(m1):
    """`jacobi_sn_quarter_period` is within 1 ulp of mpmath's complete elliptic integral of the 1st kind."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        expected = float(mpmath.ellipk(1 - mpmath.mpf(m1)))

    # --- act / assert -----------------
    assert abs(jacobi_sn_quarter_period(m1) - expected) <= math.ulp(expected)


@pytest.mark.parametrize("m1", _VALUES_OF_M1)
@pytest.mark.parametrize("n_quarter_periods", [0, 1, 2, 3, -1, -6, 2**31])
def test_jacobi_sn_agrees_with_mpmath(m1, n_quarter_periods):
    """`jacobi_sn` has a relative error of at most 1e-13 against mpmath, next to a zero, on a flank and on a crest."""
    # --- arrange / act / assert -------
    with mpmath.workdps(_MPMATH_DIGITS):
        m = 1 - mpmath.mpf(m1)
        quarter_period = mpmath.ellipk(m)
        for offset in (-0.9, -0.5, -1e-9, 1e-9, 0.02, 0.5):
            x = float((n_quarter_periods + offset) * quarter_period)
            expected = mpmath.ellipfun("sn", x, m=m)
            assert abs(jacobi_sn(x, m1) - expected) <= 1e-13 * abs(expected), offset


@pytest.mark.parametrize("m1", _VALUES_OF_M1)
def test_jacobi_sn_is_0_at_0(m1):
    """`jacobi_sn` is exactly 0 at its zero ``x = 0``, the only one that is a float64."""
    assert jacobi_sn(0.0, m1) == 0.0


@pytest.mark.parametrize("x, m1", [(1.0, 0.0), (1.0, 0.75), (math.inf, 0.5), (math.nan, 0.5), (1.0, math.nan)])
def test_jacobi_sn_is_nan_outside_its_range(x, m1):
    """`jacobi_sn` is NaN for ``m1`` outside ``(0, 1/2]``, and for an infinite or NaN argument."""
    assert math.isnan(jacobi_sn(x, m1))


@pytest.mark.parametrize("m1", [0.0, 0.75, math.nan])
def test_quarter_period_is_nan_outside_its_range(m1):
    """`jacobi_sn_quarter_period` is NaN for ``m1`` outside ``(0, 1/2]``, and for NaN."""
    assert math.isnan(jacobi_sn_quarter_period(m1))
