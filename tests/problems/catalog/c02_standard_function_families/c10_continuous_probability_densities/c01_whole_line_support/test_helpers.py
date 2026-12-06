"""The helpers of the densities with whole-line support compute ``|r + u| - |r|`` with full precision."""

import mpmath
import pytest

from sunnbear._core.problems.catalog.c02_standard_function_families.c10_continuous_probability_densities.c01_whole_line_support.helpers import (  # noqa: E501
    abs_value_difference,
)


@pytest.mark.parametrize("r", [-3.0, -0.1, 0.1, 3.0])
@pytest.mark.parametrize("u_over_r", [-2.5, -1.5, -1.0, -0.5, -1e-12, 0.0, 1e-15, 0.7])
def test_abs_value_difference_is_exact_on_both_sides_of_0(r, u_over_r):
    """`abs_value_difference` is within 1 rounding of ``|r + u| - |r|``, also next to ``u = 0`` and where ``r + u``
    lies across 0 from ``r``."""
    # --- arrange ----------------------
    u = u_over_r * r
    with mpmath.workdps(40):
        expected = float(abs(mpmath.mpf(r) + mpmath.mpf(u)) - abs(mpmath.mpf(r)))

    # --- act --------------------------
    value = abs_value_difference(r, u)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=2.3e-16, abs=0.0)
