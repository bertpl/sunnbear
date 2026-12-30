"""The Jacobi theta functions agree with mpmath, also next to their roots and for an x many periods away from 0."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import jacobi_theta_1, jacobi_theta_3_difference

from .mpmath_theta_functions import (
    mpmath_jacobi_theta_1_by_gaussian_sum,
    mpmath_jacobi_theta_3_by_gaussian_sum,
    n_digits_of_cancellation,
)


def _mpmath_jacobi_theta_1(x: float, q1: float) -> mpmath.mpf:
    """Return ``theta_1(x, q)`` for ``q = 1 - q1``, with enough digits for the cancellation in mpmath's series."""
    with mpmath.workdps(int(40 + n_digits_of_cancellation(q1))):
        return mpmath.jtheta(1, mpmath.mpf(x), 1 - mpmath.mpf(q1))


def _mpmath_jacobi_theta_3_difference(x: mpmath.mpf, r: float, q1: float) -> mpmath.mpf:
    """Return ``theta_3(x, q) - theta_3(r, q)`` for ``q = 1 - q1``, with enough digits for an x next to a root.

    For a small ``q1``, mpmath's series takes too long, so the function then uses
    `mpmath_jacobi_theta_3_by_gaussian_sum`.
    """
    if q1 >= 0.1:
        with mpmath.workdps(int(80 + n_digits_of_cancellation(q1))):
            q = 1 - mpmath.mpf(q1)
            return mpmath.jtheta(3, x, q) - mpmath.jtheta(3, mpmath.mpf(r), q)
    else:
        with mpmath.workdps(80):
            value_at_r = mpmath_jacobi_theta_3_by_gaussian_sum(mpmath.mpf(r), q1)
            return mpmath_jacobi_theta_3_by_gaussian_sum(x, q1) - value_at_r


# ==================================================================================================
#  jacobi_theta_1
# ==================================================================================================
# The values of q1 lie on both sides of 1 - exp(-pi) = 0.9568, where `jacobi_theta_1` switches from a Fourier series to
# a sum of Gaussian functions.
@pytest.mark.parametrize("q1", [1.0 - 1e-6, 0.96, 0.9569, 0.9567, 0.5, 0.1, 0.01])
@pytest.mark.parametrize("n_half_periods", [0, -1, 2, 5, 2**31])
def test_jacobi_theta_1_agrees_with_mpmath(q1, n_half_periods):
    """`jacobi_theta_1` has a relative error of at most 1e-12 against mpmath, both next to a zero and next to a peak."""
    # --- arrange / act / assert -------
    for offset in (-1.5, -0.4, -1e-9, 1e-9, 0.01, 0.8, 1.57):
        x = n_half_periods * math.pi + offset
        expected = _mpmath_jacobi_theta_1(x, q1)
        assert abs(jacobi_theta_1(x, q1) - expected) <= 1e-12 * abs(expected), x


@pytest.mark.parametrize("q1, highest_relative_error", [(1e-3, 1e-12), (1e-4, 1e-12), (1e-5, 1e-11), (1e-7, 1e-10)])
@pytest.mark.parametrize("n_half_periods", [0, -1, 2, 5, 2**31])
def test_jacobi_theta_1_agrees_with_mpmath_on_narrow_peaks(q1, highest_relative_error, n_half_periods):
    """For a ``q1`` close to 0, `jacobi_theta_1` agrees with mpmath up to 25 peak widths away from a peak."""
    # --- arrange / act / assert -------
    for n_widths in (-25.0, -5.0, -1.0, 0.0, 0.1, 1.0, 10.0, 25.0):
        x = (n_half_periods + 0.5) * math.pi + n_widths * math.sqrt(q1)
        with mpmath.workdps(60):
            expected = mpmath_jacobi_theta_1_by_gaussian_sum(mpmath.mpf(x), q1)
        assert abs(jacobi_theta_1(x, q1) - expected) <= highest_relative_error * abs(expected), x


@pytest.mark.parametrize("q1", [0.99, 0.5, 0.01, 1e-7])
def test_jacobi_theta_1_is_0_at_0(q1):
    """`jacobi_theta_1` is exactly 0 at its zero ``x = 0``, the only one that is a float64."""
    assert jacobi_theta_1(0.0, q1) == 0.0


@pytest.mark.parametrize(
    "x, q1", [(1.0, 0.0), (1.0, 1.0), (1.0, -0.5), (1.0, 1.5), (1.1e12, 0.5), (math.nan, 0.5), (1.0, math.nan)]
)
def test_jacobi_theta_1_is_nan_outside_its_range(x, q1):
    """`jacobi_theta_1` is NaN for a ``q1`` outside ``(0, 1)``, for ``|x|`` above 1e12, and for NaN."""
    assert math.isnan(jacobi_theta_1(x, q1))


# ==================================================================================================
#  jacobi_theta_3_difference
# ==================================================================================================
_HALF_PI = 0.5 * math.pi
# The values of q1 lie on both sides of 1 - exp(-pi) = 0.9568, where the function switches from a Fourier series to a
# sum of Gaussian functions.
#
# The values of r lie next to a crest, next to a lowest point, and on both sides of pi/4, where the function switches
# from distances from a crest to distances from a lowest point. For a small q1, r is given in widths of a peak, because
# theta_3(r) underflows far from a crest.
_Q1_AND_R = [
    (q1, r)
    for q1 in (0.995, 0.9569, 0.9567, 0.5, 0.1, 0.01)
    for r in (2.0**-20, 0.78, 0.79, 1.0, _HALF_PI - 0.125, _HALF_PI - 2.0**-20)
] + [
    (q1, n_widths * math.sqrt(q1))
    for q1 in (2.0**-10, 2.0**-20, 2.0**-40, 2.0**-60)
    for n_widths in (0.001, 1.0, 5.0, 18.0)
]


@pytest.mark.parametrize("q1, r", _Q1_AND_R)
def test_jacobi_theta_3_difference_agrees_with_mpmath(q1, r):
    """`jacobi_theta_3_difference` has a relative error of at most 1e-12 against mpmath in the first half period."""
    # --- arrange / act / assert -------
    for x in (0.0, 1e-9, 0.5 * r, 0.99 * r, min(1.01 * r, 1.57), 0.78, 0.79, 1.57, _HALF_PI):
        expected = _mpmath_jacobi_theta_3_difference(mpmath.mpf(x), r, q1)
        assert abs(jacobi_theta_3_difference(x, x - r, r, q1) - expected) <= 1e-12 * abs(expected), x


@pytest.mark.parametrize("q1, r", _Q1_AND_R)
def test_jacobi_theta_3_difference_agrees_with_mpmath_next_to_its_root(q1, r):
    """`jacobi_theta_3_difference` has a relative error of at most 1e-12, also for an offset too small to change x."""
    # --- arrange ----------------------
    ulp = math.ulp(r)

    # --- act / assert -----------------
    for offset in (-1e-9 * r, -3 * ulp, -ulp, -1e-20 * r, 1e-20 * r, ulp, 3 * ulp, 1e-9 * r):
        with mpmath.workdps(80):
            x = mpmath.mpf(r) + mpmath.mpf(offset)
            expected = _mpmath_jacobi_theta_3_difference(x, r, q1)
        assert abs(jacobi_theta_3_difference(r + offset, offset, r, q1) - expected) <= 1e-12 * abs(expected), offset


@pytest.mark.parametrize("n_periods", [1, -1, 2**10, 2**30])
@pytest.mark.parametrize(
    "q1, r",
    [(0.97, 0.5), (0.5, _HALF_PI - 2.0**-20), (0.1, 1.0), (0.01, 1.5), (2.0**-30, 2.0**-15), (2.0**-30, 2.0**-11)],
)
def test_jacobi_theta_3_difference_agrees_with_mpmath_in_later_periods(n_periods, q1, r):
    """`jacobi_theta_3_difference` has a relative error of at most 1e-12 next to roots and crests far from 0."""
    # --- arrange ----------------------
    crest = n_periods * math.pi
    x_values = [crest, crest + _HALF_PI]
    for root in (crest - r, crest + r):
        x_values += [root, math.nextafter(root, -math.inf), math.nextafter(root, math.inf), root + 1e-9 * abs(crest)]

    # --- act / assert -----------------
    for x in x_values:
        expected = _mpmath_jacobi_theta_3_difference(mpmath.mpf(x), r, q1)
        assert abs(jacobi_theta_3_difference(x, x - r, r, q1) - expected) <= 1e-12 * abs(expected), x


@pytest.mark.parametrize("q1", [0.97, 0.5, 2.0**-40])
@pytest.mark.parametrize("r", [2.0**-20, 1.0, _HALF_PI])
def test_jacobi_theta_3_difference_is_0_at_its_root(q1, r):
    """`jacobi_theta_3_difference` is exactly 0 at the offset 0, also for ``r = pi/2``."""
    assert jacobi_theta_3_difference(r, 0.0, r, q1) == 0.0


@pytest.mark.parametrize("q1", [math.ulp(0.0), 1.0 - 2.0**-53])
def test_jacobi_theta_3_difference_is_accurate_for_the_lowest_and_highest_q1(q1):
    """`jacobi_theta_3_difference` has a relative error of at most 1e-12 for the q1 closest to 0 and to 1."""
    # --- arrange / act / assert -------
    expected = _mpmath_jacobi_theta_3_difference(mpmath.mpf(0), 1.0, q1)
    assert abs(jacobi_theta_3_difference(0.0, -1.0, 1.0, q1) - expected) <= 1e-12 * expected


@pytest.mark.parametrize(
    "x, offset, r, q1",
    [
        (1.0, 0.0, 1.0, 0.0),
        (1.0, 0.0, 1.0, 1.0),
        (1.0, 1.0, 0.0, 0.5),
        (1.6, 0.0, 1.6, 0.5),
        (1.1e12, 1.1e12, 1.0, 0.5),
        (math.inf, math.inf, 1.0, 0.5),
        (1.0, math.inf, 1.0, 0.5),
        (math.nan, 0.0, 1.0, 0.5),
        (1.0, math.nan, 1.0, 0.5),
        (1.0, 0.0, math.nan, 0.5),
        (1.0, 0.0, 1.0, math.nan),
    ],
)
def test_jacobi_theta_3_difference_is_nan_outside_its_range(x, offset, r, q1):
    """`jacobi_theta_3_difference` is NaN for an argument outside its range, and for an infinite or NaN argument."""
    assert math.isnan(jacobi_theta_3_difference(x, offset, r, q1))
