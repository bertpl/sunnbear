import math
import random

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    dawson_function,
    dawson_function_difference,
    erf_difference,
    erfi,
    erfi_difference,
)
from sunnbear._core.utils.math_functions.special_functions import dawson_erf_and_erfi

_MPMATH_DIGITS = 60
# A difference with |offset| down to 2^-50 cancels about 15 digits of the 2 values, and up to 20 on the decay of the
# Dawson function, so the differences need more digits.
_MPMATH_DIGITS_FOR_DIFFERENCES = 100
_N_RANDOM_ARGUMENTS = 200
_DAWSON_FUNCTION_ULPS = 3.0
# `erfi` calls `math.exp`, whose errors differ between platforms; the bound leaves 2 ulps of margin above the documented
# 6 ulps.
_ERFI_ULPS = 8.0


def _mpmath_dawson_function(x: mpmath.mpf) -> mpmath.mpf:
    """Return the Dawson function from mpmath's ``erfi``."""
    x = mpmath.mpf(x)
    return mpmath.sqrt(mpmath.pi) / 2 * mpmath.exp(-x * x) * mpmath.erfi(x)


def test_tables_hold_the_values_and_derivatives_of_mpmath():
    """The 2 tables hold the float64 values of the Dawson function and its derivative at the multiples of 1/2."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS):
        xs = [mpmath.mpf(i) / 2 for i in range(len(dawson_erf_and_erfi.DAWSON_FUNCTION_VALUES))]
        expected_values = [float(_mpmath_dawson_function(x)) for x in xs]
        expected_derivatives = [float(1 - 2 * x * _mpmath_dawson_function(x)) for x in xs]

    # --- assert -----------------------
    assert list(dawson_erf_and_erfi.DAWSON_FUNCTION_VALUES) == expected_values
    assert list(dawson_erf_and_erfi.DAWSON_FUNCTION_DERIVATIVES) == expected_derivatives


@pytest.mark.parametrize(
    "function, mpmath_function, x_low, x_high, ulps",
    [
        pytest.param(dawson_function, _mpmath_dawson_function, 1e-9, 0.25, _DAWSON_FUNCTION_ULPS, id="dawson-near-0"),
        pytest.param(dawson_function, _mpmath_dawson_function, 0.25, 7.0, _DAWSON_FUNCTION_ULPS, id="dawson-tables"),
        pytest.param(dawson_function, _mpmath_dawson_function, 7.0, 60.0, _DAWSON_FUNCTION_ULPS, id="dawson-decay"),
        pytest.param(erfi, mpmath.erfi, 1e-9, 7.0, _ERFI_ULPS, id="erfi-up-to-7"),
        pytest.param(erfi, mpmath.erfi, 7.0, 26.71, _ERFI_ULPS, id="erfi-up-to-its-overflow"),
    ],
)
def test_function_agrees_with_mpmath(function, mpmath_function, x_low, x_high, ulps):
    """Each function is within `ulps` ulps of mpmath's value on each range, and is odd."""
    # --- arrange ----------------------
    rng = random.Random(x_low)
    arguments = [rng.uniform(x_low, x_high) for _ in range(_N_RANDOM_ARGUMENTS)]

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for x in arguments:
            exact = mpmath_function(x)
            assert abs(mpmath.mpf(function(x)) - exact) <= ulps * math.ulp(float(exact)), x
            assert function(-x) == -function(x)


@pytest.mark.parametrize(
    "function, x, expected",
    [
        (dawson_function, 0.0, 0.0),
        (dawson_function, 1e300, 5e-301),
        (dawson_function, math.inf, 0.0),
        (dawson_function, math.nan, math.nan),
        (erfi, 0.0, 0.0),
        (erfi, 26.72, math.inf),
        (erfi, -1e300, -math.inf),
        (erfi, math.inf, math.inf),
        (erfi, math.nan, math.nan),
    ],
)
def test_function_at_special_values(function, x, expected):
    """The Dawson function decays to 0, erfi overflows to ±infinity, and both are 0 at 0 and NaN for NaN."""
    assert function(x) == pytest.approx(expected, abs=0.0, nan_ok=True)


# The ranges of r leave out the neighborhood of the maximum of the Dawson function, where its derivative is close to 0
# and the difference is no longer proportional to offset.
@pytest.mark.parametrize(
    "function_difference, mpmath_function, r_low, r_high",
    [
        pytest.param(dawson_function_difference, _mpmath_dawson_function, r_low, r_high, id=f"dawson-{r_low}-{r_high}")
        for r_low, r_high in [(0.0, 0.0), (-0.8, 0.8), (1.05, 7.0), (7.0, 64.0)]
    ]
    + [
        pytest.param(erfi_difference, mpmath.erfi, r_low, r_high, id=f"erfi-{r_low}-{r_high}")
        for r_low, r_high in [(0.0, 0.0), (-1.0, 1.0), (1.0, 26.0)]
    ]
    + [
        pytest.param(erf_difference, mpmath.erf, r_low, r_high, id=f"erf-{r_low}-{r_high}")
        for r_low, r_high in [(0.0, 0.0), (-1.0, 1.0), (1.0, 5.0)]
    ],
)
def test_difference_keeps_its_relative_accuracy(function_difference, mpmath_function, r_low, r_high):
    """Where the function sums the Taylor series, its result has a relative error of at most 1e-13 against mpmath, also
    for an ``offset`` many orders of magnitude below ``r``."""
    # --- arrange ----------------------
    rng = random.Random(r_low)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        r = rng.uniform(r_low, r_high)
        largest_offset = min(0.5, 1.0 / (1.0 + abs(r)))
        arguments.append((rng.choice([-1.0, 1.0]) * largest_offset * 2.0 ** rng.uniform(-50.0, 0.0), r))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        for offset, r in arguments:
            exact = mpmath_function(mpmath.mpf(r) + mpmath.mpf(offset)) - mpmath_function(mpmath.mpf(r))
            assert abs(mpmath.mpf(function_difference(offset, r)) - exact) <= 1e-13 * abs(exact), (offset, r)


@pytest.mark.parametrize(
    "function_difference, function",
    [
        pytest.param(dawson_function_difference, dawson_function, id="dawson"),
        pytest.param(erfi_difference, erfi, id="erfi"),
    ],
)
@pytest.mark.parametrize(
    "offset, r",
    [
        (0.0, 0.0),
        (0.0, 1.25),
        (0.75, 0.25),
        (-3.0, 1.0),
        (1e-300, 1e299),
        (0.01, 28.0),
        (-math.inf, 0.5),
        (math.nan, 0.5),
        (0.5, math.nan),
    ],
)
def test_difference_at_special_values(function_difference, function, offset, r):
    """Each function returns the difference of the 2 values for a large ``|offset|``, 0 at ``offset = 0``, and NaN where
    ``r`` or ``offset`` is NaN, or where ``|r|`` is above 27 and both values of erfi overflow."""
    assert function_difference(offset, r) == pytest.approx(
        function(r + offset) - function(r), rel=1e-14, abs=1e-15, nan_ok=True
    )


@pytest.mark.parametrize("r", [0.0, 0.5, 3.0, 16.0, 25.0, -0.5, -3.0, -16.0])
@pytest.mark.parametrize("offset", [-40.0, -3.0, -0.75, -1e-3, 1e-12, 0.05, 0.6, 4.0, 2.0**40])
def test_erf_difference_keeps_its_relative_accuracy_far_from_0(offset, r):
    """`erf_difference` is within 1e-14 of mpmath, relatively, plus the effect of rounding ``r + offset`` to float64,
    also where ``erf(r)`` rounds to 1 or -1."""
    # --- arrange ----------------------
    with mpmath.workdps(_MPMATH_DIGITS_FOR_DIFFERENCES):
        x = mpmath.mpf(r) + mpmath.mpf(offset)
        # erf is odd, so the difference of its values at r and x is that of 1 - erf at |r| and at x*sign(r)
        sign = -1 if r < 0.0 else 1
        exact = sign * (mpmath.erfc(sign * mpmath.mpf(r)) - mpmath.erfc(sign * x))
        rounding_effect = mpmath.exp(-x * x) * math.ulp(r + offset)

        # --- act / assert -----------------
        error = abs(mpmath.mpf(erf_difference(offset, r)) - exact)
        assert error <= 1e-14 * abs(exact) + rounding_effect


@pytest.mark.parametrize(
    "offset, r, expected",
    [
        (0.0, 0.5, 0.0),
        (1e-300, 1e299, 0.0),
        (0.01, -28.0, 0.0),
        (math.inf, 0.0, 1.0),
        (-math.inf, 0.0, -1.0),
        (math.nan, 0.5, math.nan),
        (0.5, math.nan, math.nan),
    ],
)
def test_erf_difference_at_special_values(offset, r, expected):
    """`erf_difference` is 0 at ``offset = 0`` and where ``1 - |erf|`` underflows, reaches the limits ±1, and is NaN for
    NaN."""
    assert erf_difference(offset, r) == pytest.approx(expected, abs=0.0, nan_ok=True)
