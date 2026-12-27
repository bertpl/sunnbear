import random

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c14_science_engineering_and_finance import (
    f04_reduced_van_der_waals_isotherm as isotherm,
)

# Next to the critical point, the 2 pressures differ by about offset^3, and offset goes down to 2^-50, so the reference
# loses up to 45 digits.
_MPMATH_DIGITS = 100
_N_RANDOM_ARGUMENTS = 300


def _mpmath_van_der_waals_pressure(volume: mpmath.mpf, temperature: float) -> mpmath.mpf:
    """Return ``8*T/(3*v - 1) - 3/v^2`` in mpmath."""
    return 8 * mpmath.mpf(temperature) / (3 * volume - 1) - 3 / volume**2


@pytest.mark.parametrize("highest_temperature", [1.0, 2.0])
def test_van_der_waals_pressure_difference_agrees_with_mpmath(highest_temperature):
    """At and above the critical temperature, where only ``offset = 0`` gives a 0, the function is within 1e-14
    of mpmath's value, relatively, for reference volumes at the critical volume and right of it."""
    # --- arrange ----------------------
    rng = random.Random(highest_temperature)
    arguments = []
    for _ in range(_N_RANDOM_ARGUMENTS):
        d = rng.choice([0.0, 1.0]) * 2.0 ** rng.uniform(-30.0, 2.0)
        offset = rng.choice([-0.5, 2.0**30]) * 2.0 ** rng.uniform(-50.0, 0.0)
        arguments.append((offset, d, rng.uniform(1.0, highest_temperature)))

    # --- act / assert -----------------
    with mpmath.workdps(_MPMATH_DIGITS):
        for offset, d, temperature in arguments:
            reference_volume = 1 + mpmath.mpf(d)
            exact = _mpmath_van_der_waals_pressure(
                reference_volume + mpmath.mpf(offset), temperature
            ) - _mpmath_van_der_waals_pressure(reference_volume, temperature)
            error = abs(mpmath.mpf(isotherm.van_der_waals_pressure_difference(offset, d, temperature)) - exact)
            assert error <= 1e-14 * abs(exact), (offset, d, temperature)


@pytest.mark.parametrize("offset, expected", [(-0.5, 2.25), (-1.0 / 3.0, 0.0), (0.0, 0.0), (1.0, 0.0)])
def test_van_der_waals_pressure_difference_below_the_critical_temperature(offset, expected):
    """Below the critical temperature, the difference from the pressure at the critical volume has its exact value.

    At ``T = 15/16``, the pressure is 3/4 at the volumes 2/3, 1 and 2, and 3 at the volume 1/2.
    """
    assert isotherm.van_der_waals_pressure_difference(offset, 0.0, 0.9375) == pytest.approx(
        expected, rel=1e-14, abs=1e-14
    )
