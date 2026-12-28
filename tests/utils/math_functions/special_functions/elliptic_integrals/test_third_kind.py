import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    complete_elliptic_integral_third_kind_difference,
    incomplete_elliptic_integral_third_kind_difference,
)

# The difference between 2 values of up to about 1e37 is as small as about 1e-16 where phi lies between 2 steps, so the
# subtraction cancels up to about 53 digits.
_MPMATH_DIGITS = 80
# At the ends of the parameter ranges, 1 - m1 needs 300 digits to hold an m1 of 1e-300 in the incomplete integral, and
# 100 digits to hold an m1 of 1e-100 in the complete integral.
#
# The integrals can also reach about 1e300 and 1e100 there, so the subtraction can cancel about as many digits again.
_MPMATH_DIGITS_AT_ENDS_OF_PARAMETER_RANGES_OF_INCOMPLETE_INTEGRAL = 700
_MPMATH_DIGITS_AT_ENDS_OF_PARAMETER_RANGES_OF_COMPLETE_INTEGRAL = 260
_N_RANDOM_ARGUMENTS = 25

# Each entry draws an angle phi for 1 kind of location. The steps lie at the odd multiples of pi/2 for m1 or n1 close to
# 0, and at the multiples of pi for a large n1. The odd multiples of pi/4 are the borders between the segments of the
# integration range.
_PHI_DRAWS = {
    "at pi/2": lambda rng: 0.5 * math.pi,
    "next to pi/2": lambda rng: 0.5 * math.pi + rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-30.0, 0.0),
    "at 0": lambda rng: 0.0,
    "next to 0": lambda rng: rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-30.0, 0.0),
    "at an odd multiple of pi/4": lambda rng: rng.choice([-3.0, -1.0, 1.0, 3.0]) * 0.25 * math.pi,
    "anywhere": lambda rng: rng.uniform(-10.0, 10.0),
}


# ==================================================================================================
#  Incomplete integral
# ==================================================================================================
@pytest.mark.parametrize("phi_draw_name", list(_PHI_DRAWS))
@pytest.mark.parametrize("log2_offset_low, log2_offset_high", [(-52.0, -20.0), (-20.0, -2.0), (-2.0, 5.0)])
def test_incomplete_integral_difference_keeps_its_relative_accuracy(phi_draw_name, log2_offset_low, log2_offset_high):
    """The difference is within 1e-14 of mpmath's, relatively, for offsets from a few ulps to several periods."""
    # --- arrange ----------------------
    rng = random.Random(f"{phi_draw_name} {log2_offset_low}")

    # --- act / assert -----------------
    for _ in range(_N_RANDOM_ARGUMENTS):
        _assert_incomplete_integral_difference_is_accurate(
            offset=rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(log2_offset_low, log2_offset_high),
            phi=_PHI_DRAWS[phi_draw_name](rng),
            m1=10.0 ** rng.uniform(-24.0, 0.0),
            n1=10.0 ** rng.uniform(-24.0, 24.0),
        )


@pytest.mark.parametrize("m1, n1", [(1e-24, 1e-10), (1e-6, 1e-24), (1e-12, 1e24)])
@pytest.mark.parametrize("phi", [0.0, 0.5 * math.pi, -0.7])
def test_incomplete_integral_difference_is_accurate_next_to_every_split_of_the_range(phi, m1, n1):
    """The difference is within 1e-14 of mpmath's where ``phi + offset`` is next to a multiple of ``pi/8``."""
    # --- arrange / act / assert -------
    # the function integrates up to 3/8*pi from the multiple of pi/2 nearest to phi as 1 segment, and splits a longer
    # range at the odd multiples of pi/4; the steps lie at multiples of pi/2
    for n_eighths in (-9, -4, -3, 2, 3, 7):
        for distance in (-1e-9, 0.0, 1e-9):
            offset = 0.125 * n_eighths * math.pi + distance - phi
            _assert_incomplete_integral_difference_is_accurate(offset, phi, m1, n1)


@pytest.mark.parametrize("m1, n1", [(1e-6, 1e-3), (0.1, 1e6)])
@pytest.mark.parametrize(
    "offset, phi",
    [(2.0**30, 0.5 * math.pi), (-1e6, 0.0), (2.0**50, 1.0), (1e-3, 1e6), (0.5, -(2.0**30)), (3.0, 2.0**50)],
)
def test_incomplete_integral_difference_is_accurate_many_periods_away(offset, phi, m1, n1):
    """The difference is within 1e-14 of mpmath's for an ``offset`` or a ``phi`` of many periods."""
    _assert_incomplete_integral_difference_is_accurate(offset, phi, m1, n1)


@pytest.mark.parametrize("m1", [1e-300, 1.0])
@pytest.mark.parametrize("n1", [1e-300, 1.0, 1e300])
@pytest.mark.parametrize("phi", [0.0, 0.5 * math.pi])
def test_incomplete_integral_difference_is_accurate_at_the_ends_of_the_parameter_ranges(phi, m1, n1):
    """The difference is within 1e-14 of mpmath's at the lowest and highest ``m1`` and ``n1``."""
    # --- arrange / act / assert -------
    for offset in (1e-3, -4.0):
        _assert_incomplete_integral_difference_is_accurate(
            offset, phi, m1, n1, mpmath_digits=_MPMATH_DIGITS_AT_ENDS_OF_PARAMETER_RANGES_OF_INCOMPLETE_INTEGRAL
        )


@pytest.mark.parametrize(
    "offset, phi, m1, n1, expected",
    [
        (0.0, 0.5, 0.25, 0.5, 0.0),
        (1.0, 0.5, 0.0, 0.5, math.nan),
        (1.0, 0.5, 1.5, 0.5, math.nan),
        (1.0, 0.5, 0.25, 0.0, math.nan),
        (1.0, 0.5, 0.25, -1.0, math.nan),
        (1.0, 0.5, 0.25, math.inf, math.nan),
        (2.0**51, 0.5, 0.25, 0.5, math.nan),
        (1.0, -math.inf, 0.25, 0.5, math.nan),
        (math.nan, 0.5, 0.25, 0.5, math.nan),
        (1.0, math.nan, 0.25, 0.5, math.nan),
        (1.0, 0.5, math.nan, 0.5, math.nan),
        (1.0, 0.5, 0.25, math.nan, math.nan),
    ],
)
def test_incomplete_integral_difference_at_special_values(offset, phi, m1, n1, expected):
    """The difference is 0 at ``offset = 0``, and NaN for an argument outside its range, infinite or NaN."""
    # --- arrange / act / assert -------
    value = incomplete_elliptic_integral_third_kind_difference(offset, phi, m1, n1)
    assert value == pytest.approx(expected, abs=0.0, nan_ok=True)


# ==================================================================================================
#  Complete integral
# ==================================================================================================
@pytest.mark.parametrize("log2_relative_offset_low, log2_relative_offset_high", [(-50.0, -20.0), (-20.0, 1.0)])
@pytest.mark.parametrize("is_n1_equal_to_m1_at_root", [False, True])
def test_complete_integral_difference_keeps_its_relative_accuracy(
    is_n1_equal_to_m1_at_root, log2_relative_offset_low, log2_relative_offset_high
):
    """The difference is within 1e-14 of mpmath's, relatively, for ``|offset/m1_at_root|`` from 2^-50 to 2."""
    # --- arrange ----------------------
    rng = random.Random(f"{is_n1_equal_to_m1_at_root} {log2_relative_offset_low}")

    # --- act / assert -----------------
    for _ in range(_N_RANDOM_ARGUMENTS):
        m1_at_root = 2.0 ** rng.uniform(-60.0, 60.0)
        relative_offset = 2.0 ** rng.uniform(log2_relative_offset_low, log2_relative_offset_high)
        # a negative offset stays above -m1_at_root, so that m1 stays above 0
        if relative_offset < 0.9:
            relative_offset *= rng.choice([-1.0, 1.0])
        # where n1, m1 and m1_at_root are nearly equal, the error of the trapezoidal rule is largest
        if is_n1_equal_to_m1_at_root:
            n1 = m1_at_root
        else:
            n1 = 2.0 ** rng.uniform(-60.0, 60.0)
        offset = relative_offset * m1_at_root
        with mpmath.workdps(_MPMATH_DIGITS):
            exact = mpmath.ellippi(1 - mpmath.mpf(n1), 1 - (mpmath.mpf(m1_at_root) + offset)) - mpmath.ellippi(
                1 - mpmath.mpf(n1), 1 - mpmath.mpf(m1_at_root)
            )
            value = complete_elliptic_integral_third_kind_difference(m1_at_root + offset, offset, m1_at_root, n1)
            assert abs(value - exact) <= 1e-14 * abs(exact), (offset, m1_at_root, n1)


@pytest.mark.parametrize(
    "log10_highest, mpmath_digits, n_random_arguments",
    [
        (18.0, _MPMATH_DIGITS, _N_RANDOM_ARGUMENTS),
        (100.0, _MPMATH_DIGITS_AT_ENDS_OF_PARAMETER_RANGES_OF_COMPLETE_INTEGRAL, 3),
    ],
)
def test_complete_integral_difference_is_accurate_between_any_2_parameters(
    log10_highest, mpmath_digits, n_random_arguments
):
    """The difference is within 1e-14 of mpmath's for parameters that differ by many orders of magnitude."""
    # --- arrange ----------------------
    rng = random.Random(log10_highest)
    exponents = [[rng.uniform(-log10_highest, log10_highest) for _ in range(3)] for _ in range(n_random_arguments)]
    exponents += [[-log10_highest, 0.0, log10_highest], [log10_highest, -log10_highest, -log10_highest]]

    # --- act / assert -----------------
    with mpmath.workdps(mpmath_digits):
        for log10_m1, log10_m1_at_root, log10_n1 in exponents:
            m1, m1_at_root, n1 = 10.0**log10_m1, 10.0**log10_m1_at_root, 10.0**log10_n1
            n = 1 - mpmath.mpf(n1)
            exact = mpmath.ellippi(n, 1 - mpmath.mpf(m1)) - mpmath.ellippi(n, 1 - mpmath.mpf(m1_at_root))
            value = complete_elliptic_integral_third_kind_difference(m1, m1 - m1_at_root, m1_at_root, n1)
            assert abs(value - exact) <= 1e-14 * abs(exact), (m1, m1_at_root, n1)


@pytest.mark.parametrize(
    "m1, offset, m1_at_root, n1, expected",
    [
        (0.5, 0.0, 0.5, 0.25, 0.0),
        (0.0, -0.5, 0.5, 0.25, math.nan),
        (0.5, 0.5, 0.0, 0.25, math.nan),
        (0.75, 0.25, 0.5, 0.0, math.nan),
        (0.75, 0.25, 0.5, -1.0, math.nan),
        (math.inf, math.inf, 0.5, 0.25, math.nan),
        (0.75, math.inf, 0.5, 0.25, math.nan),
        (0.75, math.nan, 0.5, 0.25, math.nan),
        (0.75, 0.25, 0.5, math.nan, math.nan),
    ],
)
def test_complete_integral_difference_at_special_values(m1, offset, m1_at_root, n1, expected):
    """The difference is 0 at ``offset = 0``, and NaN for an argument outside its range, infinite or NaN."""
    # --- arrange / act / assert -------
    value = complete_elliptic_integral_third_kind_difference(m1, offset, m1_at_root, n1)
    assert value == pytest.approx(expected, abs=0.0, nan_ok=True)


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _assert_incomplete_integral_difference_is_accurate(
    offset: float, phi: float, m1: float, n1: float, mpmath_digits: int = _MPMATH_DIGITS
) -> None:
    """Assert that the difference is within 1e-14 of mpmath's, relatively."""
    with mpmath.workdps(mpmath_digits):
        m, n = 1 - mpmath.mpf(m1), 1 - mpmath.mpf(n1)
        exact = mpmath.ellippi(n, mpmath.mpf(phi) + mpmath.mpf(offset), m) - mpmath.ellippi(n, mpmath.mpf(phi), m)
        value = incomplete_elliptic_integral_third_kind_difference(offset, phi, m1, n1)
        assert abs(value - exact) <= 1e-14 * abs(exact), (offset, phi, m1, n1)
