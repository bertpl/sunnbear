"""`dirichlet_eta_difference` agrees with mpmath next to every kind of root and far from it, at the borders between its
methods, and at special values."""

import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions.special_functions.dirichlet_eta import dirichlet_eta_difference

_MPMATH_DIGITS = 60
# For a large r, where eta is close to its limit 1, eta(r + offset) - eta(r) is at most about 2^-r, so mpmath needs
# more digits.
_MPMATH_DIGITS_FOR_LARGE_R = 180
_N_RANDOM_ARGUMENTS = 200
# `dirichlet_eta_difference` calls functions of the platform's math library, such as `math.pow`, whose errors differ
# between platforms; the bound leaves 4 ulps of margin above the 6 ulps that the function documents.
_ULPS_AT_A_ROOT_OF_ETA = 10.0


def _mpmath_difference(offset: float, r: float) -> mpmath.mpf:
    """Return ``eta(r + offset) - eta(r)`` at mpmath's present precision."""
    return mpmath.altzeta(mpmath.mpf(r) + mpmath.mpf(offset)) - mpmath.altzeta(mpmath.mpf(r))


# ==================================================================================================
#  r is a root of eta
# ==================================================================================================
# Each entry draws an offset from the root r of eta such that r + offset lies in 1 of the critical places or ranges.
_OFFSET_DRAWS = {
    "next to r": lambda rng, r: rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-80.0, 0.0),
    "next to any root of eta": lambda rng, r: (
        -2.0 * rng.randint(1, 60) - r + rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-45.0, 0.0)
    ),
    "next to 0": lambda rng, r: -r + rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-60.0, 0.0),
    "next to 1, the pole of zeta": lambda rng, r: 1.0 - r + rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(-52.0, 0.0),
    "from -122 to 2": lambda rng, r: rng.uniform(-122.0, 2.0) - r,
    "right of r, up to 2^40": lambda rng, r: 2.0 ** rng.uniform(0.0, 40.0),
}


@pytest.mark.parametrize("draw_name", list(_OFFSET_DRAWS))
def test_difference_at_a_root_of_eta_is_within_a_few_ulps(draw_name):
    """At a negative even integer ``r``, the result is within `_ULPS_AT_A_ROOT_OF_ETA` of mpmath's ``eta(r + offset)``,
    also where ``offset`` is far below the spacing of the floats next to ``r``."""
    # --- arrange ----------------------
    rng = random.Random(draw_name)
    roots = [rng.choice([-2.0, -4.0, -16.0, -64.0, -118.0]) for _ in range(_N_RANDOM_ARGUMENTS)]
    arguments = [(_OFFSET_DRAWS[draw_name](rng, r), r) for r in roots]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for offset, r in arguments:
            exact = mpmath.altzeta(mpmath.mpf(r) + mpmath.mpf(offset))
            error = abs(mpmath.mpf(dirichlet_eta_difference(offset, r)) - exact)
            assert error <= _ULPS_AT_A_ROOT_OF_ETA * math.ulp(float(exact)), (offset, r)


# ==================================================================================================
#  r is any other root
# ==================================================================================================
@pytest.mark.parametrize(
    "r_low, r_high, log2_offset_low, log2_offset_high, relative_error_bound",
    [
        # next to the root, on both sides of the minimum of eta at -3.04
        (-4.0, -3.1, -70.0, -10.0, 1e-8),
        (-3.0, -2.0, -70.0, -10.0, 3e-9),
        (-2.0, 0.0, -70.0, -10.0, 2e-11),
        # farther from the root, down to x = -122 and up to x = 2^40
        (-4.0, -3.1, -10.0, 40.0, 1e-10),
        (-3.0, -2.0, -10.0, 40.0, 1e-10),
        (-2.0, 0.0, -10.0, 40.0, 1e-11),
        # from 0 on, also on the near-flat approach to 1
        (0.0, 1.0, -70.0, 40.0, 1e-13),
        (1.0, 10.0, -70.0, 40.0, 2e-14),
        (10.0, 60.0, -70.0, 40.0, 1e-14),
        (60.0, 400.0, -70.0, 40.0, 5e-14),
    ],
)
def test_difference_keeps_its_relative_accuracy(r_low, r_high, log2_offset_low, log2_offset_high, relative_error_bound):
    """Between -4 and 400, the result is within the bound of mpmath's ``eta(r + offset) - eta(r)``, relatively.

    The bound grows toward -4 for an ``offset`` close to 0, because the terms of the alternating sum cancel there.
    """
    # --- arrange ----------------------
    rng = random.Random(f"{r_low} {log2_offset_low}")
    arguments = []
    while len(arguments) < _N_RANDOM_ARGUMENTS:
        r = rng.uniform(r_low, r_high)
        offset = rng.choice([-1.0, 1.0]) * 2.0 ** rng.uniform(log2_offset_low, log2_offset_high)
        if r + offset > -122.0:
            arguments.append((offset, r))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS if r_high <= 10.0 else _MPMATH_DIGITS_FOR_LARGE_R):
        for offset, r in arguments:
            exact = _mpmath_difference(offset, r)
            error = abs(mpmath.mpf(dirichlet_eta_difference(offset, r)) - exact)
            assert error <= relative_error_bound * abs(exact), (offset, r)


@pytest.mark.parametrize("side", [-1.0, 1.0])
@pytest.mark.parametrize(
    "border_offset, r",
    [
        (2.0**-10, -3.9),
        (-(2.0**-10), -2.1),
        (2.0**-10, -1.0),
        (-0.5, 0.5),  # r + offset is 0, the lower end of the sum's range
        (-8.0, 8.0),
        (2.0**-10, 0.0),
    ],
)
def test_difference_agrees_with_mpmath_on_both_sides_of_a_border_between_methods(border_offset, r, side):
    """Just below and just above an ``offset`` at which the method changes, the result is within 1e-8 of mpmath."""
    # --- arrange ----------------------
    offset = border_offset * (1.0 + side * 2.0**-40)
    with mpmath.workdps(_MPMATH_DIGITS):
        expected = float(_mpmath_difference(offset, r))

    # --- act --------------------------
    difference = dirichlet_eta_difference(offset, r)

    # --- assert -----------------------
    assert difference == pytest.approx(expected, rel=1e-8, abs=0.0)


# ==================================================================================================
#  Special values
# ==================================================================================================
@pytest.mark.parametrize(
    "offset, r, expected",
    [
        (0.0, -2.0, 0.0),
        (0.0, -3.5, 0.0),
        (0.0, 3.0, 0.0),
        (-2.0, -2.0, 0.0),  # r + offset is another root of eta
        (3.0, -2.0, math.log(2.0)),  # r + offset is 1, the pole of zeta
        (math.inf, 1.0, 1.0 - math.log(2.0)),
        (-217.5, -2.0, -math.inf),  # eta(-219.5) is about -5e310, beyond the largest float64
        (-218.5, -2.0, math.inf),
        (math.nan, 0.5, math.nan),
        (math.nan, -2.0, math.nan),
        (0.5, math.nan, math.nan),
    ],
)
def test_difference_at_special_values(offset, r, expected):
    """The result is 0 for ``offset = 0``, finite where ``r + offset`` is the pole of zeta, infinite where ``eta``
    overflows, and NaN for NaN."""
    assert dirichlet_eta_difference(offset, r) == pytest.approx(expected, rel=1e-15, abs=0.0, nan_ok=True)
