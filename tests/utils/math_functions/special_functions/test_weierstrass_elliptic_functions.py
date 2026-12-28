"""The Weierstrass functions agree with mpmath, also next to a root, a zero or a pole many periods away from 0."""

import math

import mpmath
import numpy as np
import pytest

from sunnbear._core.utils.double_double import DoubleDouble, two_sum
from sunnbear._core.utils.math_functions import weierstrass_p_difference, weierstrass_sigma, weierstrass_zeta

from .mpmath_theta_functions import n_digits_of_cancellation
from .mpmath_weierstrass_elliptic_functions import (
    mpmath_weierstrass_p_difference,
    mpmath_weierstrass_sigma,
    mpmath_weierstrass_zeta,
    rate_and_n_columns_per_side,
)

_MPMATH_DIGITS = 60
# This is a distance from an even number that no float64 has, except next to 0.
_TINY_DISTANCE = 2.0**-60
# The values lie on both sides of q1 = 1 - exp(-pi) = 0.95679, where the functions switch between their 2 series.
_Q1_VALUES = [2.0**-20, 0.01, 0.5, 0.9, 0.9567, 0.9568, 0.99, 1.0 - 2.0**-40]
_OFFSETS_FROM_EVEN_NUMBER = [-1.0, -0.6, -1e-9, -_TINY_DISTANCE, _TINY_DISTANCE, 2.0**-20, 0.02, 0.3, 0.7, 0.999]


# ==================================================================================================
#  References in mpmath
# ==================================================================================================
@pytest.mark.parametrize("q1", [0.99, 0.9, 0.3])
@pytest.mark.parametrize("x", [0.3, -1.25, 3.75])
def test_references_agree_with_theta_functions(q1, x):
    """The references agree with mpmath's theta functions (DLMF 23.6.8, 23.6.9, 23.6.13 and 23.6.14) to 40 digits."""
    # --- arrange ----------------------
    r = 0.6
    # the additional digits make up for the cancellation in mpmath's series at a nome close to 1
    with mpmath.workdps(_MPMATH_DIGITS + int(n_digits_of_cancellation(q1))):
        q = 1 - mpmath.mpf(q1)
        theta, theta_first_derivative, theta_second_derivative = (
            mpmath.jtheta(1, mpmath.pi * x / 2, q, k) for k in range(3)
        )
        theta_r, theta_r_first_derivative, theta_r_second_derivative = (
            mpmath.jtheta(1, mpmath.pi * r / 2, q, k) for k in range(3)
        )
        theta_first_derivative_at_0 = mpmath.jtheta(1, 0, q, 1)
        eta_1 = -(mpmath.pi**2) / 12 * mpmath.jtheta(1, 0, q, 3) / theta_first_derivative_at_0

        # --- act ----------------------
        p_difference = (mpmath.pi / 2) ** 2 * (
            (theta_first_derivative / theta) ** 2
            - theta_second_derivative / theta
            - (theta_r_first_derivative / theta_r) ** 2
            + theta_r_second_derivative / theta_r
        )
        zeta = eta_1 * x + mpmath.pi / 2 * theta_first_derivative / theta
        sigma = 2 / mpmath.pi * mpmath.exp(eta_1 * mpmath.mpf(x) ** 2 / 2) * theta / theta_first_derivative_at_0

    # --- assert -----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        x, r = mpmath.mpf(x), mpmath.mpf(r)
        assert mpmath.almosteq(p_difference, mpmath_weierstrass_p_difference(x, r, q1), 1e-40)
        assert mpmath.almosteq(zeta, mpmath_weierstrass_zeta(x, q1), 1e-40)
        assert mpmath.almosteq(sigma, mpmath_weierstrass_sigma(x, q1), 1e-40)


# ==================================================================================================
#  p
# ==================================================================================================
def test_p_agrees_with_the_sum_over_the_lattice():
    """`weierstrass_p_difference` agrees with the definition of ``p`` as a sum over the lattice (DLMF 23.2.4)."""
    # --- arrange ----------------------
    x, r, q1 = 0.3, 0.8, 0.9
    half_period_along_y = -math.log1p(-q1) / math.pi
    m, n = np.meshgrid(np.arange(-300, 301), np.arange(-300, 301))
    lattice = 2.0 * m + 2.0j * half_period_along_y * n
    expected = float(np.sum(1.0 / (x - lattice) ** 2 - 1.0 / (r - lattice) ** 2).real)

    # --- act / assert -----------------
    # the lattice points outside this part of the lattice change the sum by about 1e-6
    assert weierstrass_p_difference(DoubleDouble(x, 0.0), x - r, r, q1) == pytest.approx(expected, rel=1e-5)


# At the smallest values of q1, p is so flat a short distance from its pole that the difference of 2 of its values
# underflows there, so r lies close to 0.
@pytest.mark.parametrize(
    "q1, r",
    [(2.0**-40, 2.0**-40), (2.0**-40, 2.0**-36), (2.0**-20, 2.0**-20), (2.0**-20, 2.0**-15), (0.01, 0.3)]
    + [(q1, r) for q1 in _Q1_VALUES[2:] for r in (2.0**-20, 0.3, 1.0 - 2.0**-20, 1.0)],
)
@pytest.mark.parametrize("n_periods", [0, 1, -1, 2**20])
def test_p_agrees_with_mpmath(q1, r, n_periods):
    """`weierstrass_p_difference` has a relative error of at most 1e-12, also next to a root and next to a pole."""
    # --- arrange ----------------------
    offsets_from_pole = [-1.0, -0.4, -_TINY_DISTANCE, _TINY_DISTANCE, 0.01, 0.7, 0.999]
    for relative_offset in (0.0, -1e-3, 1e-9, -1e-9, 4e-16, -4e-16):
        offsets_from_pole += [r * (1.0 + relative_offset), -r * (1.0 + relative_offset)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for s in offsets_from_pole:
            x = two_sum(2.0 * n_periods, s)
            exact_x = mpmath.mpf(x.hi) + mpmath.mpf(x.lo)
            offset = float(exact_x - mpmath.mpf(r))
            expected = mpmath_weierstrass_p_difference(exact_x, mpmath.mpf(r), q1)
            assert abs(weierstrass_p_difference(x, offset, r, q1) - expected) <= 1e-12 * abs(expected), x


@pytest.mark.parametrize("x", [0.0, 2.0, -4.0])
@pytest.mark.parametrize("q1", [0.5, 0.99])
def test_p_is_infinite_at_its_poles(x, q1):
    """`weierstrass_p_difference` is infinite at an even number."""
    assert weierstrass_p_difference(DoubleDouble(x, 0.0), x - 0.5, 0.5, q1) == math.inf


@pytest.mark.parametrize("q1", [2.0**-1000, 1e-100])
@pytest.mark.parametrize("x", [_TINY_DISTANCE, 0.5, 1.0, 3.5])
def test_p_is_finite_for_an_extremely_small_q1(x, q1):
    """`weierstrass_p_difference` underflows to 0 where ``p(x)`` and ``p(r)`` differ by less than the smallest
    float64."""
    assert weierstrass_p_difference(DoubleDouble(x, 0.0), x - 0.5, 0.5, q1) == 0.0


# ==================================================================================================
#  zeta
# ==================================================================================================
@pytest.mark.parametrize("q1", _Q1_VALUES)
@pytest.mark.parametrize("n_periods", [0, 1, -3, 2**14, 2**20])
def test_zeta_agrees_with_mpmath(q1, n_periods):
    """`weierstrass_zeta` has an error of at most 3e-15 times the sum of the sizes of its terms."""
    # --- arrange / act / assert -------
    with mpmath.workdps(_MPMATH_DIGITS):
        rate, _ = rate_and_n_columns_per_side(q1)
        for s in _OFFSETS_FROM_EVEN_NUMBER:
            x = two_sum(2.0 * n_periods, s)
            exact_x = mpmath.mpf(x.hi) + mpmath.mpf(x.lo)
            size_of_terms = 1 / abs(s) + (1 + rate + rate**2 / 3) * abs(exact_x)
            assert abs(weierstrass_zeta(x, q1) - mpmath_weierstrass_zeta(exact_x, q1)) <= 3e-15 * size_of_terms, x


@pytest.mark.parametrize("x", [0.0, 2.0, -4.0])
@pytest.mark.parametrize("q1", [0.5, 0.99])
def test_zeta_is_nan_at_its_poles(x, q1):
    """`weierstrass_zeta` is NaN at an even number, where the sign of ``zeta`` changes at a pole."""
    assert math.isnan(weierstrass_zeta(DoubleDouble(x, 0.0), q1))


# ==================================================================================================
#  sigma
# ==================================================================================================
@pytest.mark.parametrize("q1", _Q1_VALUES)
@pytest.mark.parametrize("n_periods", [0, 1, -2, 7, 20])
def test_sigma_agrees_with_mpmath(q1, n_periods):
    """`weierstrass_sigma` is within 5e-12 of mpmath, relatively, plus 1e-300 absolutely, also next to a zero."""
    # --- arrange / act / assert -------
    with mpmath.workdps(_MPMATH_DIGITS):
        for s in _OFFSETS_FROM_EVEN_NUMBER:
            x = two_sum(2.0 * n_periods, s)
            expected = mpmath_weierstrass_sigma(mpmath.mpf(x.hi) + mpmath.mpf(x.lo), q1)
            assert abs(weierstrass_sigma(x, q1) - expected) <= 5e-12 * abs(expected) + 1e-300, x


@pytest.mark.parametrize("q1", [0.8, 0.8069, 0.81])
def test_sigma_agrees_with_mpmath_far_from_0(q1):
    """`weierstrass_sigma` is within 4e-11 of mpmath, relatively, for ``|x|`` around 120.

    So far from 0, ``sigma`` stays within the range of float64 only for a ``q1`` close to 0.81.
    """
    # --- arrange / act / assert -------
    with mpmath.workdps(_MPMATH_DIGITS):
        for s in _OFFSETS_FROM_EVEN_NUMBER:
            x = two_sum(120.0, s)
            expected = mpmath_weierstrass_sigma(mpmath.mpf(x.hi) + mpmath.mpf(x.lo), q1)
            assert abs(weierstrass_sigma(x, q1) - expected) <= 4e-11 * abs(expected), x


@pytest.mark.parametrize("x", [0.0, 2.0, -4.0, 2.0**40])
@pytest.mark.parametrize("q1", [2.0**-1000, 0.5, 0.99])
def test_sigma_is_0_at_its_zeros(x, q1):
    """`weierstrass_sigma` is exactly 0 at an even number, also where its exponential factor overflows."""
    assert weierstrass_sigma(DoubleDouble(x, 0.0), q1) == 0.0


@pytest.mark.parametrize("x, q1, expected", [(59.0, 0.99, -math.inf), (61.0, 0.99, math.inf), (61.0, 2.0**-1000, 0.0)])
def test_sigma_overflows_and_underflows(x, q1, expected):
    """`weierstrass_sigma` is infinite with the sign of ``sigma`` where it overflows, and 0 where it underflows."""
    assert weierstrass_sigma(DoubleDouble(x, 0.0), q1) == expected


# ==================================================================================================
#  Outside the range
# ==================================================================================================
@pytest.mark.parametrize(
    "x, q1",
    [(0.5, q1) for q1 in (0.0, 2.0**-1001, 1.0, -0.5, math.nan)]
    + [(x, 0.5) for x in (2.0**51, -(2.0**51), math.inf, -math.inf, math.nan)],
)
def test_functions_are_nan_outside_their_range(x, q1):
    """All 3 functions are NaN for ``q1`` outside ``[2^-1000, 1)``, for ``|x|`` above 2^50, and for NaN."""
    # --- arrange / act / assert -------
    x = DoubleDouble(x, 0.0)
    assert math.isnan(weierstrass_p_difference(x, 0.1, 0.4, q1))
    assert math.isnan(weierstrass_zeta(x, q1))
    assert math.isnan(weierstrass_sigma(x, q1))


@pytest.mark.parametrize("offset, r", [(0.1, 0.0), (0.1, 1.5), (0.1, math.nan), (math.nan, 0.4), (math.inf, 0.4)])
def test_p_is_nan_outside_its_range(offset, r):
    """`weierstrass_p_difference` is NaN for ``r`` outside ``(0, 1]``, and for an infinite or NaN offset."""
    assert math.isnan(weierstrass_p_difference(DoubleDouble(0.5, 0.0), offset, r, 0.5))
