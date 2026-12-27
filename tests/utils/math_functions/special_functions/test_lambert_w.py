"""`lambert_w_minus_level` agrees with mpmath on both branches, also next to their start and next to its root."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import LOWEST_X_OF_LAMBERT_W, lambert_w_minus_level

# mpmath computes the reference values with this many decimal digits.
_MPMATH_DIGITS = 50
# The largest errors that the tests allow, in ulps and as a relative error. They are about 3 times the largest ones
# measured on macOS.
_MAX_ERROR_IN_ULPS = 8
_MAX_RELATIVE_ERROR = 1e-14

# The x-values at which the function switches from the iteration next to the start to another one, on both branches,
# and from Halley's method to Newton's method, on the main branch.
_X_AT_END_OF_START_ITERATION = LOWEST_X_OF_LAMBERT_W + 0.25 / math.e
_X_AT_END_OF_HALLEY_ITERATION = 3.0


def _mpmath_lambert_w(x: float, is_main_branch: bool) -> mpmath.mpf:
    """Return ``W(x)`` in mpmath, with the start of both branches at `LOWEST_X_OF_LAMBERT_W`.

    Next to the start, mpmath's ``W`` is evaluated at ``x`` plus the distance from that float to -1/e. Further right,
    that distance is negligible.
    """
    if x < -0.27:
        shifted_x = mpmath.mpf(x) - mpmath.mpf(LOWEST_X_OF_LAMBERT_W) - mpmath.exp(-1)
    else:
        shifted_x = mpmath.mpf(x)
    if is_main_branch:
        return mpmath.lambertw(shifted_x, 0).real
    else:
        return mpmath.lambertw(shifted_x, -1).real


def _floats_around(x: float) -> list[float]:
    """Return `x` and the 2 floats next to it on each side."""
    return [x + i * math.ulp(x) for i in range(-2, 3)]


_X_VALUES_NEXT_TO_START = [
    *(LOWEST_X_OF_LAMBERT_W + i * math.ulp(LOWEST_X_OF_LAMBERT_W) for i in (1, 2, 3, 1000)),
    *(LOWEST_X_OF_LAMBERT_W + 2.0**-k for k in range(4, 50, 3)),
    *_floats_around(_X_AT_END_OF_START_ITERATION),
]
# Each entry holds the x-values of 1 range of 1 branch.
_X_VALUES = {
    ("main", "next to the start"): _X_VALUES_NEXT_TO_START,
    ("main", "around 0"): [0.0, *(side * x for side in (-1.0, 1.0) for x in (5e-324, 1e-310, 1e-200, 1e-9, 0.01, 0.2))],
    ("main", "around the switch to the logarithms"): [1.0, 2.0, *_floats_around(_X_AT_END_OF_HALLEY_ITERATION), 4.0],
    ("main", "up to 2^1000"): [1.7 * 2.0**k for k in (*range(3, 60, 4), 60, 200, 999)],
    ("2nd", "next to the start"): _X_VALUES_NEXT_TO_START,
    ("2nd", "up to -2^-60"): [-0.27, -0.2, *(-1.3 * 2.0**-k for k in range(4, 60, 4))],
    ("2nd", "up to -2^-1000"): [-(2.0**-k) for k in range(60, 1001, 47)],
}


@pytest.mark.parametrize("branch, range_name", list(_X_VALUES))
def test_lambert_w_minus_level_agrees_with_mpmath(branch, range_name):
    """At each x-value, the function agrees with mpmath for levels from extremely close to ``W(x)`` to far from it.

    The levels include 1 that the branch does not reach. The allowed error is:

    - where the result lies within 1/2 of 0: `_MAX_RELATIVE_ERROR`, plus the effect of `_MAX_ERROR_IN_ULPS` ulps in
      ``x``;
    - elsewhere: `_MAX_ERROR_IN_ULPS` ulps of ``|W(x)| + |level|``.
    """
    # --- arrange ----------------------
    is_main_branch = branch == "main"

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in _X_VALUES[branch, range_name]:
            w = _mpmath_lambert_w(x, is_main_branch)
            effect_of_ulp_in_x = abs(mpmath.exp(-w) / (1 + w)) * math.ulp(x)
            for relative_offset in (0.0, 1e-15, -1e-12, 1e-6, -0.01, 0.09, -0.11, 0.5, -2.0):
                level_plus_1 = float((1 + w) * (1 + mpmath.mpf(relative_offset)))
                level = mpmath.mpf(level_plus_1) - 1
                exact = w - level
                if abs(exact) < 0.5:
                    max_error = _MAX_RELATIVE_ERROR * abs(exact) + _MAX_ERROR_IN_ULPS * effect_of_ulp_in_x
                else:
                    max_error = _MAX_ERROR_IN_ULPS * math.ulp(float(abs(w) + abs(level)))
                error = abs(lambert_w_minus_level(x, level_plus_1, is_main_branch) - exact)
                assert error <= max_error, (x, level_plus_1)


@pytest.mark.parametrize(
    "x, level_plus_1, is_main_branch", [(2.0**1020, 702.0, True), (-5e-324, -750.0, False), (-5e-324, -751.0, False)]
)
def test_lambert_w_minus_level_for_an_extreme_level(x, level_plus_1, is_main_branch):
    """Where ``exp(level)`` or its reciprocal could overflow, the function still agrees with mpmath to 1e-12."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        exact = float(_mpmath_lambert_w(x, is_main_branch) - (mpmath.mpf(level_plus_1) - 1))

    # --- act / assert -----------------
    assert lambert_w_minus_level(x, level_plus_1, is_main_branch) == pytest.approx(exact, rel=0.0, abs=1e-12)


@pytest.mark.parametrize("x", [LOWEST_X_OF_LAMBERT_W, math.nextafter(LOWEST_X_OF_LAMBERT_W, -1.0), -1.0])
@pytest.mark.parametrize("is_main_branch", [True, False])
@pytest.mark.parametrize("level_plus_1", [2.0**-30, -(2.0**-30), 3.0, -3.0, 0.0])
def test_lambert_w_counts_as_minus_1_at_and_below_the_start(x, is_main_branch, level_plus_1):
    """At and below the float nearest to -1/e, the function returns ``-1 - level`` on both branches."""
    assert lambert_w_minus_level(x, level_plus_1, is_main_branch) == -level_plus_1


def test_lowest_x_of_lambert_w_is_the_float_nearest_to_minus_1_over_e():
    """`LOWEST_X_OF_LAMBERT_W` is the float nearest to -1/e, and lies below it."""
    with mpmath.workdps(_MPMATH_DIGITS):
        exact = -mpmath.exp(-1)
        assert float(exact) == LOWEST_X_OF_LAMBERT_W
        assert exact > LOWEST_X_OF_LAMBERT_W
