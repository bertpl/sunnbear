"""The Jacobi elliptic functions and their quarter period agree with mpmath, also next to a zero many periods away."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import jacobi_cn, jacobi_dn_difference, jacobi_quarter_period, jacobi_sn

# The values of m1 lie on both sides of the limit below which `jacobi_sn` returns a tanh, and reach both ends of the
# range.
_M1_VALUES = [0.5, 0.1, 1e-6, 2.0**-60, 2.0**-60.1, 1e-40, 2.0**-700, 2.0**-1000]
# `jacobi_cn`, `jacobi_dn_difference` and `jacobi_quarter_period` also take an m1 between 1/2 and 1, unlike `jacobi_sn`.
_M1_VALUES_ABOVE_ONE_HALF = [0.6, 0.75, 0.9, 0.99, 1.0 - 2.0**-30]
_FUNCTIONS_AND_M1_VALUES = [
    *((jacobi_sn, "sn", m1) for m1 in _M1_VALUES),
    *((jacobi_cn, "cn", m1) for m1 in _M1_VALUES + _M1_VALUES_ABOVE_ONE_HALF),
]
# m = 1 - m1 needs 301 digits to hold an m1 of 2^-1000.
_MPMATH_DIGITS = 340


# ==================================================================================================
#  Quarter period
# ==================================================================================================
@pytest.mark.parametrize("m1", _M1_VALUES + _M1_VALUES_ABOVE_ONE_HALF)
def test_quarter_period_agrees_with_mpmath(m1):
    """`jacobi_quarter_period` is within 1 ulp of mpmath's complete elliptic integral of the 1st kind."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        expected = float(mpmath.ellipk(1 - mpmath.mpf(m1)))

    # --- act / assert -----------------
    assert abs(jacobi_quarter_period(m1) - expected) <= math.ulp(expected)


@pytest.mark.parametrize("m1", [0.0, 1.0, math.nan])
def test_quarter_period_is_nan_outside_its_range(m1):
    """`jacobi_quarter_period` is NaN for ``m1`` outside ``(0, 1)``, and for NaN."""
    assert math.isnan(jacobi_quarter_period(m1))


# ==================================================================================================
#  sn and cn
# ==================================================================================================
# cn falls to 2^-500 between its crests at m1 = 2^-1000, and there the rounding of x costs cn more digits than it costs
# sn.
@pytest.mark.parametrize("function, mpmath_name, m1", _FUNCTIONS_AND_M1_VALUES)
@pytest.mark.parametrize("n_quarter_periods", [0, 1, 2, 3, -1, -6, 2**31])
def test_sn_and_cn_agree_with_mpmath(function, mpmath_name, m1, n_quarter_periods):
    """`jacobi_sn` and `jacobi_cn` have a small relative error next to a zero, on a flank and on a crest."""
    # --- arrange ----------------------
    tolerance = {"sn": 1e-13, "cn": 2e-13}[mpmath_name]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        m = 1 - mpmath.mpf(m1)
        quarter_period = mpmath.ellipk(m)
        # the nearest multiple of K changes halfway between 2 multiples
        for offset in (-0.9, -0.501, -0.499, -1e-9, 1e-9, 0.02, 0.499, 0.501):
            x = float((n_quarter_periods + offset) * quarter_period)
            expected = mpmath.ellipfun(mpmath_name, x, m=m)
            assert abs(function(x, m1) - expected) <= tolerance * abs(expected), offset


@pytest.mark.parametrize(
    "function, mpmath_name, m1, n_quarter_periods",
    [
        (function, mpmath_name, m1, n_quarter_periods)
        for function, mpmath_name, m1 in _FUNCTIONS_AND_M1_VALUES
        for n_quarter_periods in {"sn": (2, 2**31), "cn": (1, 2**31 + 1)}[mpmath_name]
    ],
)
def test_sn_and_cn_keep_their_relative_accuracy_at_the_floats_next_to_a_zero(
    function, mpmath_name, m1, n_quarter_periods
):
    """`jacobi_sn` and `jacobi_cn` have a relative error of at most 1e-13 within a few ulps of a zero."""
    # --- arrange / act / assert -------
    with mpmath.workdps(_MPMATH_DIGITS):
        m = 1 - mpmath.mpf(m1)
        zero = float(n_quarter_periods * mpmath.ellipk(m))
        for n_ulps in (-3, -1, 0, 1, 3):
            x = zero + n_ulps * math.ulp(zero)
            expected = mpmath.ellipfun(mpmath_name, x, m=m)
            assert abs(function(x, m1) - expected) <= 1e-13 * abs(expected), n_ulps


@pytest.mark.parametrize("function, expected", [(jacobi_sn, 0.0), (jacobi_cn, 1.0)])
@pytest.mark.parametrize("m1", _M1_VALUES)
def test_sn_and_cn_are_exact_at_0(function, expected, m1):
    """`jacobi_sn` is exactly 0 at its zero ``x = 0``, the only one that is a float64, and `jacobi_cn` is 1 there."""
    assert function(0.0, m1) == expected


@pytest.mark.parametrize("function, m1_above_range", [(jacobi_sn, 0.75), (jacobi_cn, 1.0)])
def test_sn_and_cn_are_nan_outside_their_range(function, m1_above_range):
    """`jacobi_sn` is NaN for ``m1`` outside ``(0, 1/2]``, `jacobi_cn` for ``m1`` outside ``(0, 1)``, and both for an
    infinite or NaN argument."""
    for x, m1 in [(1.0, 0.0), (1.0, m1_above_range), (math.inf, 0.5), (math.nan, 0.5), (1.0, math.nan)]:
        assert math.isnan(function(x, m1)), (x, m1)


@pytest.mark.parametrize("x", [2.0**51, -(2.0**51)])
def test_cn_is_nan_for_an_x_above_its_limit(x):
    """`jacobi_cn` is NaN for ``|x|`` above 2^50."""
    assert math.isnan(jacobi_cn(x, 0.5))


# ==================================================================================================
#  Difference of 2 values of dn
# ==================================================================================================
@pytest.mark.parametrize("m1", _M1_VALUES + _M1_VALUES_ABOVE_ONE_HALF)
@pytest.mark.parametrize("distance", [2.0**-20, 1.0])
@pytest.mark.parametrize("is_r_near_crest", [True, False])
def test_dn_difference_agrees_with_mpmath(m1, distance, is_r_near_crest):
    """`jacobi_dn_difference` has a relative error of at most 2e-13, also next to its zeros and where ``x - r`` is no
    float64."""
    # --- arrange ----------------------
    if is_r_near_crest:
        r = distance
    else:
        # dn has its lowest point at K
        r = jacobi_quarter_period(m1) - distance

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        m = 1 - mpmath.mpf(m1)
        quarter_period = mpmath.ellipk(m)
        dn_r = mpmath.ellipfun("dn", r, m=m)
        # next to the zero at r, the test gives an offset that r + offset as a float64 does not hold
        offsets = [math.ulp(r), -3 * math.ulp(r), 1e-9 * r, -1e-9 * r]
        points = [(r + offset, offset, mpmath.mpf(r) + offset) for offset in offsets]
        # the other zeros are 2*j*K + r and 2*j*K - r
        zeros = [2 * j * quarter_period + sign * r for j, sign in ((0, -1), (1, -1), (1, 1), (2**30, -1), (2**30, 1))]
        x_values = [float(zero) + n_ulps * math.ulp(float(zero)) for zero in zeros for n_ulps in (-3, 3)]
        x_values += [float(factor * quarter_period) for factor in (-0.6, 0.0, 0.3, 1.0, 1.7, 2**31 + 0.8)]
        points += [(x, x - r, x) for x in x_values]
        for x, offset, exact_x in points:
            expected = mpmath.ellipfun("dn", exact_x, m=m) - dn_r
            assert abs(jacobi_dn_difference(x, offset, r, m1) - expected) <= 2e-13 * abs(expected), (x, offset)


def test_cn_and_dn_difference_agree_with_mpmath_at_the_highest_m1():
    """At the largest float64 below 1, `jacobi_cn` and `jacobi_dn_difference` have a relative error of at most 1e-12."""
    # --- arrange ----------------------
    m1, r = math.nextafter(1.0, 0.0), 0.75

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        m = 1 - mpmath.mpf(m1)
        for x in (-1.25, 0.0, 0.74, 0.76, 1.57, 1.58, 3.0, 1e6):
            expected_cn = mpmath.ellipfun("cn", x, m=m)
            expected_difference = mpmath.ellipfun("dn", x, m=m) - mpmath.ellipfun("dn", r, m=m)
            assert abs(jacobi_cn(x, m1) - expected_cn) <= 1e-12 * abs(expected_cn), x
            assert abs(jacobi_dn_difference(x, x - r, r, m1) - expected_difference) <= 1e-12 * abs(
                expected_difference
            ), x


@pytest.mark.parametrize("m1", _M1_VALUES)
@pytest.mark.parametrize("x, offset", [(0.75, 0.0), (-0.75, -1.5)])
def test_dn_difference_is_0_at_r_and_at_minus_r(m1, x, offset):
    """`jacobi_dn_difference` is exactly 0 at its zeros ``r`` and ``-r``."""
    assert jacobi_dn_difference(x, offset, 0.75, m1) == 0.0


@pytest.mark.parametrize(
    "x, offset, r, m1",
    [
        (1.5, 1.0, 0.5, 0.0),
        (1.5, 1.0, 0.5, 1.0),
        (1.5, 1.0, 0.5, math.nan),
        (2.0**51, 1.0, 0.5, 0.5),
        (1.5, 2.0**51, 0.5, 0.5),
        (1.5, 1.0, -(2.0**51), 0.5),
        (math.nan, 1.0, 0.5, 0.5),
        (1.5, math.nan, 0.5, 0.5),
        (1.5, 1.0, math.nan, 0.5),
    ],
)
def test_dn_difference_is_nan_outside_its_range(x, offset, r, m1):
    """`jacobi_dn_difference` is NaN for ``m1`` outside ``(0, 1)``, where another argument is huge, and for NaN."""
    assert math.isnan(jacobi_dn_difference(x, offset, r, m1))
