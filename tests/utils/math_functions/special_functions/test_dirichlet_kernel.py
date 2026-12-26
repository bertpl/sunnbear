"""`dirichlet_kernel_minus_level` agrees with mpmath, also next to its peaks, its zeros and the crossings of a level."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import dirichlet_kernel_minus_level

# mpmath computes the reference values with this many decimal digits.
_MPMATH_DIGITS = 80


def _mpmath_dirichlet_kernel_minus_level(x: float, n: float, level: float) -> mpmath.mpf:
    """Return ``sin(n*x/2)/(n*sin(x/2)) - level`` in mpmath, with the limit 1 of the quotient at ``x = 0``."""
    half_x = mpmath.mpf(x) / 2
    if x == 0.0:
        return 1 - mpmath.mpf(level)
    else:
        return mpmath.sin(n * half_x) / (n * mpmath.sin(half_x)) - mpmath.mpf(level)


def _flank_crossing_of_level(n: float, level: float) -> mpmath.mpf:
    """Return the x-value at which the kernel falls through a level above 0 on the right flank of its peak at 0."""
    lower, upper = mpmath.mpf(0), 2 * mpmath.pi / n
    for _ in range(4 * _MPMATH_DIGITS):
        middle = (lower + upper) / 2
        if _mpmath_dirichlet_kernel_minus_level(middle, n, level) > 0:
            lower = middle
        else:
            upper = middle
    return lower


# Each entry gives the x-value next to which the test compares the function with mpmath, for the kernel's n, the level,
# and the index of a peak.
_LOCATIONS = {
    "at a peak": lambda n, level, i_peak: 2 * mpmath.pi * i_peak,
    "at the 1st zero right of a peak": lambda n, level, i_peak: 2 * mpmath.pi * (i_peak + mpmath.mpf(1) / n),
    "at the crossing right of a peak": lambda n, level, i_peak: (
        2 * mpmath.pi * i_peak + _flank_crossing_of_level(n, level)
    ),
    "halfway between 2 peaks": lambda n, level, i_peak: 2 * mpmath.pi * i_peak + mpmath.pi,
}


@pytest.mark.parametrize("location_name", list(_LOCATIONS))
@pytest.mark.parametrize("n", [3.0, 5.0, 363.0, 2.0**20 + 1.0, 2.0**24 - 1.0])
def test_dirichlet_kernel_minus_level_agrees_with_mpmath(location_name, n):
    """The function is within 1 ulp plus ``1e-31*(1 + n*|x|)`` of mpmath's value, at the floats next to each location
    and at a small distance from it."""
    # --- arrange / act / assert -------
    with mpmath.workdps(_MPMATH_DIGITS):
        for i_peak in (0, 1, -3, 2**24):
            for level in (0.0, 0.05, 0.95):
                x_at_location = float(_LOCATIONS[location_name](n, level, i_peak))
                ulp = math.ulp(x_at_location)
                for offset in (-1e-3 / n, -2.0 * ulp, -ulp, 0.0, ulp, 1e-3 / n):
                    x = x_at_location + offset
                    exact = _mpmath_dirichlet_kernel_minus_level(x, n, level)
                    error_bound = math.ulp(float(exact)) + 1e-31 * (1.0 + n * abs(x))
                    assert abs(dirichlet_kernel_minus_level(x, n, level) - exact) <= error_bound, (x, level)


@pytest.mark.parametrize("x", [0.0, 5e-324, -1e-200, 1e-140])
def test_dirichlet_kernel_minus_level_extremely_close_to_the_peak_at_0(x):
    """The kernel is 1 there, also where products of the double-double arithmetic would underflow."""
    assert dirichlet_kernel_minus_level(x, 2.0**20 + 1.0, 0.25) == 0.75
