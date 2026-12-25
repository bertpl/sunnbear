"""The shared helpers of the density formulas compute the difference of 2 densities with full precision, also at and
past an end of the support."""

import math

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.distribution_formula_helpers import (
    HIGHEST_DENSITY_VALUE,
    density_difference,
    density_difference_off_support,
    power_limit_at_end,
)


@pytest.mark.parametrize(
    "log_density_at_root, log_density", [(-2.0, -2.0 + 1e-12), (-2.0, -2.5), (-700.0, -0.5), (-1.0, -3.0)]
)
def test_density_difference_agrees_with_the_exact_difference(log_density_at_root, log_density):
    """`density_difference` is within 1e-14 of ``p(y) - p(r)``, relatively, for a log-density ratio next to 0, below
    log(2), and above it, where it subtracts the 2 values."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath.exp(mpmath.mpf(log_density)) - mpmath.exp(mpmath.mpf(log_density_at_root)))

    # --- act --------------------------
    value = density_difference(log_density_at_root, log_density, log_density - log_density_at_root)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14, abs=0.0)


def test_density_difference_caps_a_pole():
    """Next to a pole, `density_difference` takes ``p(y)`` as `HIGHEST_DENSITY_VALUE`, so it stays finite."""
    # --- act / assert -----------------
    assert density_difference(-1.0, 1000.0, 1001.0) == HIGHEST_DENSITY_VALUE - math.exp(-1.0)


@pytest.mark.parametrize(
    "is_at_end, exponent_at_end, expected_density",
    [(True, -0.5, HIGHEST_DENSITY_VALUE), (True, 0.0, 1.0), (True, 2.0, 0.0), (False, -0.5, 0.0)],
)
def test_density_difference_off_support_takes_the_limit_at_the_end_and_0_past_it(
    is_at_end, exponent_at_end, expected_density
):
    """At the support's end, ``p`` is its limit from inside, a pole capped at `HIGHEST_DENSITY_VALUE`; past it, 0."""
    # --- act --------------------------
    value = density_difference_off_support(is_at_end, power_limit_at_end(exponent_at_end), -1.0)

    # --- assert -----------------------
    assert value == expected_density - math.exp(-1.0)
