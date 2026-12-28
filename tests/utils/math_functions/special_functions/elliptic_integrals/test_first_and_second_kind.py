import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    complete_elliptic_integral_first_kind_difference,
    complete_elliptic_integral_second_kind_difference,
    incomplete_elliptic_integral_first_kind_difference,
    incomplete_elliptic_integral_second_kind_difference,
)

# The difference between an integral's values at phi + offset and phi, with |offset| down to 2^-50, cancels about 15
# digits of these 2 values, and up to 12 more at a flat point of the integral of the 2nd kind; m = 1 - m1 needs 24
# digits to hold an m1 of 1e-24.
_MPMATH_DIGITS = 80
# m = 1 - m1 needs 300 digits to hold an m1 of 1e-300.
_MPMATH_DIGITS_AT_A_TINY_M1 = 400
_N_RANDOM_ARGUMENTS = 150

_INCOMPLETE_INTEGRAL_FUNCTIONS = [
    pytest.param(incomplete_elliptic_integral_first_kind_difference, mpmath.ellipf, id="1st-kind"),
    pytest.param(incomplete_elliptic_integral_second_kind_difference, mpmath.ellipe, id="2nd-kind"),
]
_COMPLETE_INTEGRAL_FUNCTIONS = [
    pytest.param(complete_elliptic_integral_first_kind_difference, mpmath.ellipk, id="1st-kind"),
    pytest.param(complete_elliptic_integral_second_kind_difference, mpmath.ellipe, id="2nd-kind"),
]


# Each entry draws an angle phi: at a step or flat point, next to it, halfway between 2 of them, or anywhere on 2
# periods.
_PHI_DRAWS = {
    "at pi/2": lambda rng: 0.5 * math.pi,
    "next to pi/2": lambda rng: 0.5 * math.pi + rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-30.0, 0.0),
    "at 0": lambda rng: 0.0,
    "anywhere": lambda rng: rng.uniform(-math.pi, math.pi),
}


@pytest.mark.parametrize(
    "log10_m1_low, log10_m1_high, mpmath_digits, n_random_arguments",
    [
        pytest.param(-24.0, math.log10(0.9), _MPMATH_DIGITS, _N_RANDOM_ARGUMENTS, id="moderate-m1"),
        pytest.param(-300.0, -24.0, _MPMATH_DIGITS_AT_A_TINY_M1, 10, id="tiny-m1"),
    ],
)
@pytest.mark.parametrize("function, mpmath_function", _INCOMPLETE_INTEGRAL_FUNCTIONS)
@pytest.mark.parametrize("phi_draw_name", list(_PHI_DRAWS))
@pytest.mark.parametrize("log2_u_low, log2_u_high", [(-50.0, -20.0), (-20.0, -2.0), (-2.0, 4.0)])
def test_incomplete_integral_difference_keeps_its_relative_accuracy(
    function,
    mpmath_function,
    phi_draw_name,
    log2_u_low,
    log2_u_high,
    log10_m1_low,
    log10_m1_high,
    mpmath_digits,
    n_random_arguments,
):
    """Each difference is within 1e-14 of mpmath's, relatively, plus the effect of rounding ``phi + offset`` to float64.

    The rounding of ``phi + offset`` moves the result by up to half an ulp of ``phi + offset`` times the slope at ``phi
    + offset``; next to a steep step of the integral of the 1st kind, that effect exceeds 1e-14.
    """
    # --- arrange ----------------------
    rng = random.Random(f"{phi_draw_name} {log2_u_low}")
    arguments = [
        (
            rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(log2_u_low, log2_u_high),
            _PHI_DRAWS[phi_draw_name](rng),
            10.0 ** rng.uniform(log10_m1_low, log10_m1_high),
        )
        for _ in range(n_random_arguments)
    ]

    # --- act / assert -----------------
    with mpmath.workdps(mpmath_digits):
        for offset, phi, m1 in arguments:
            m = 1 - mpmath.mpf(m1)
            angle = mpmath.mpf(phi) + mpmath.mpf(offset)
            exact = mpmath_function(angle, m) - mpmath_function(mpmath.mpf(phi), m)
            delta = mpmath.sqrt(mpmath.cos(angle) ** 2 + m1 * mpmath.sin(angle) ** 2)
            if mpmath_function is mpmath.ellipf:
                slope = 1 / delta
            else:
                slope = delta
            error = abs(mpmath.mpf(function(offset, phi, m1)) - exact)
            assert error <= 1e-14 * abs(exact) + slope * math.ulp(phi + offset), (offset, phi, m1)


@pytest.mark.parametrize("function, mpmath_function", _INCOMPLETE_INTEGRAL_FUNCTIONS)
@pytest.mark.parametrize("phi", [0.0, 0.5 * math.pi, 1.0])
def test_incomplete_integral_difference_is_accurate_at_the_lowest_m1(function, mpmath_function, phi):
    """At ``m1 = 1e-300``, each difference is within 1e-14 of mpmath's, relatively, also across a step or flat point."""
    # --- arrange / act / assert -------
    with mpmath.workdps(_MPMATH_DIGITS_AT_A_TINY_M1):
        m = 1 - mpmath.mpf(1e-300)
        for offset in (1e-3, 1.0, -4.0):
            exact = mpmath_function(mpmath.mpf(phi) + offset, m) - mpmath_function(mpmath.mpf(phi), m)
            assert abs(function(offset, phi, 1e-300) - exact) <= 1e-14 * abs(exact), (offset, phi)


@pytest.mark.parametrize("function, mpmath_function", _INCOMPLETE_INTEGRAL_FUNCTIONS)
@pytest.mark.parametrize("offset", [1e-3, 1.0, 3.0, -5.0, 1e6])
def test_incomplete_integral_difference_at_m1_1_is_the_offset(function, mpmath_function, offset):
    """At ``m1 = 1``, that is ``m = 0``, both integrals are the angle itself."""
    assert function(offset, 0.25, 1.0) == pytest.approx(offset, rel=1e-14, abs=0.0)


@pytest.mark.parametrize("function, mpmath_function", _INCOMPLETE_INTEGRAL_FUNCTIONS)
@pytest.mark.parametrize(
    "offset, phi, m1, expected",
    [
        (0.0, 0.5, 0.25, 0.0),
        (1.0, 0.5, 0.0, math.nan),
        (1.0, 0.5, 1.5, math.nan),
        (math.inf, 0.5, 0.25, math.nan),
        (1.0, -math.inf, 0.25, math.nan),
        (math.nan, 0.5, 0.25, math.nan),
        (1.0, math.nan, 0.25, math.nan),
        (1.0, 0.5, math.nan, math.nan),
    ],
)
def test_incomplete_integral_difference_at_special_values(function, mpmath_function, offset, phi, m1, expected):
    """Each difference is 0 at ``offset = 0``, and NaN for ``m1`` outside ``(0, 1]`` and for an infinite or NaN
    argument."""
    assert function(offset, phi, m1) == pytest.approx(expected, abs=0.0, nan_ok=True)


# ==================================================================================================
#  Complete integrals
# ==================================================================================================
@pytest.mark.parametrize("function, mpmath_function", _COMPLETE_INTEGRAL_FUNCTIONS)
@pytest.mark.parametrize(
    "log2_relative_offset_low, log2_relative_offset_high, rtol", [(-50.0, -2.0, 1e-14), (-2.0, 1.0, 1e-13)]
)
def test_complete_integral_difference_keeps_its_relative_accuracy(
    function, mpmath_function, log2_relative_offset_low, log2_relative_offset_high, rtol
):
    """Each difference is within ``rtol`` of mpmath's, relatively, for ``|offset/m1_at_root|`` from 2^-50 to 2."""
    # --- arrange ----------------------
    rng = random.Random(log2_relative_offset_low)

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for _ in range(_N_RANDOM_ARGUMENTS):
            m1_at_root = 2.0 ** rng.uniform(-50.0, 45.0)
            relative_offset = 2.0 ** rng.uniform(log2_relative_offset_low, log2_relative_offset_high)
            # a negative offset stays above -m1_at_root, so that m1 stays above 0
            if relative_offset < 0.9:
                relative_offset *= rng.choice([-1.0, 1.0])
            offset = relative_offset * m1_at_root
            exact = mpmath_function(1 - (mpmath.mpf(m1_at_root) + offset)) - mpmath_function(1 - mpmath.mpf(m1_at_root))
            assert abs(function(m1_at_root + offset, offset, m1_at_root) - exact) <= rtol * abs(exact), (
                offset,
                m1_at_root,
            )


@pytest.mark.parametrize("function, mpmath_function", _COMPLETE_INTEGRAL_FUNCTIONS)
def test_complete_integral_difference_is_accurate_between_any_2_parameters(function, mpmath_function):
    """Each difference is within 1e-13 of mpmath's, relatively, for 2 parameters that can differ by many orders of
    magnitude."""
    # --- arrange ----------------------
    rng = random.Random(2)

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for _ in range(_N_RANDOM_ARGUMENTS):
            m1, m1_at_root = 2.0 ** rng.uniform(-50.0, 45.0), 2.0 ** rng.uniform(-50.0, 45.0)
            exact = mpmath_function(1 - mpmath.mpf(m1)) - mpmath_function(1 - mpmath.mpf(m1_at_root))
            assert abs(function(m1, m1 - m1_at_root, m1_at_root) - exact) <= 1e-13 * abs(exact), (m1, m1_at_root)


@pytest.mark.parametrize(
    "function, m1, offset, m1_at_root, expected",
    [
        (complete_elliptic_integral_first_kind_difference, 0.5, 0.0, 0.5, 0.0),
        (complete_elliptic_integral_first_kind_difference, 0.0, -0.5, 0.5, math.nan),
        (complete_elliptic_integral_first_kind_difference, 0.5, 0.5, 0.0, math.nan),
        (complete_elliptic_integral_first_kind_difference, math.inf, math.inf, 0.5, math.nan),
        (complete_elliptic_integral_first_kind_difference, 0.5, math.nan, 0.5, math.nan),
        (complete_elliptic_integral_second_kind_difference, 0.5, 0.0, 0.5, 0.0),
        # the integral of the 2nd kind is 1 at m1 = 0, and pi/2 at m1 = 1
        (complete_elliptic_integral_second_kind_difference, 0.0, -1.0, 1.0, 1.0 - 0.5 * math.pi),
        (complete_elliptic_integral_second_kind_difference, -0.5, -1.0, 0.5, math.nan),
        (complete_elliptic_integral_second_kind_difference, 0.5, 0.5, 0.0, math.nan),
        (complete_elliptic_integral_second_kind_difference, math.nan, 0.5, 0.5, math.nan),
    ],
)
def test_complete_integral_difference_at_special_values(function, m1, offset, m1_at_root, expected):
    """Each difference is 0 at ``offset = 0``, and NaN for an argument outside its range, infinite or NaN."""
    assert function(m1, offset, m1_at_root) == pytest.approx(expected, rel=1e-15, abs=0.0, nan_ok=True)
