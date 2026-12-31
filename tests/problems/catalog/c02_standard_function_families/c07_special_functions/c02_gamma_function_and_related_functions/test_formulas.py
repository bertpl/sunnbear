"""The extremum locations of the gamma function's formula are the zeros of the digamma function."""

import mpmath

from sunnbear._core.problems.catalog.c02_standard_function_families import c07_special_functions

_EXTREMUM_LOCATIONS = (
    c07_special_functions.c02_gamma_function_and_related_functions.extremum_locations_and_pole_offset.EXTREMUM_LOCATIONS
)


def test_extremum_locations_are_the_zeros_of_the_digamma_function():
    """Each entry of `_EXTREMUM_LOCATIONS` is the float64 nearest to a zero of the digamma function: the one on
    ``x > 0``, then 1 between each 2 poles from 0 down."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = [float(mpmath.findroot(mpmath.digamma, 1.46))] + [
            float(mpmath.findroot(mpmath.digamma, (-k + 1e-9, -k + 1 - 1e-9), solver="anderson"))
            for k in range(1, len(_EXTREMUM_LOCATIONS))
        ]

    # --- assert -----------------------
    assert list(_EXTREMUM_LOCATIONS) == expected
