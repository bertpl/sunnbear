"""The helpers that every density formula shares compute the signed offset from the root and the difference of 2
densities with full precision."""

import math

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.helpers import (  # noqa: E501
    density_difference,
    offset_from_root,
)


@pytest.mark.parametrize("r, c", [(0.1, -0.07), (-31.6, 0.05), (2.5, 1e-17), (-0.3, 0.29999), (100.0, -250.0)])
@pytest.mark.parametrize("n_floats_from_root", [-3, -1, 0, 1, 3, 10_000])
def test_offset_from_root_is_the_exact_offset_rounded_once(r, c, n_floats_from_root):
    """`offset_from_root` equals ``x - c - r`` computed exactly and rounded once, at x-values a few floats from the
    root ``r + c``, also where ``|r + c|`` is smaller than ``|r|``."""
    # --- arrange ----------------------
    x = r + c
    step = math.inf if n_floats_from_root > 0 else -math.inf
    for _ in range(abs(n_floats_from_root)):
        x = math.nextafter(x, step)
    with mpmath.workdps(60):
        expected = float(mpmath.mpf(x) - mpmath.mpf(c) - mpmath.mpf(r))

    # --- act --------------------------
    value = offset_from_root(x, c, r)

    # --- assert -----------------------
    assert value == expected


@pytest.mark.parametrize(
    "log_density_at_root, log_density", [(-2.0, -2.0 + 1e-12), (-2.0, -2.5), (-700.0, -0.5), (-1.0, -3.0)]
)
def test_density_difference_agrees_with_the_exact_difference(log_density_at_root, log_density):
    """`density_difference` is within 1e-14 of ``p(y) - p(r)``, relatively, for a log-ratio next to 0, below log(2),
    and above it, where it subtracts the 2 values."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath.exp(mpmath.mpf(log_density)) - mpmath.exp(mpmath.mpf(log_density_at_root)))

    # --- act --------------------------
    value = density_difference(log_density_at_root, log_density, log_density - log_density_at_root)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14, abs=0.0)
