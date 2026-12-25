"""`nearest_multiple_of_pi_and_offset` splits x into the nearest multiple of pi and an accurate offset from it."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions.special_functions.nearest_multiple_of_pi import (
    nearest_multiple_of_pi_and_offset,
)


@pytest.mark.parametrize("n", [-3, 0, 1, 7, 2**20 + 1, 2**37])
@pytest.mark.parametrize("offset", [0.0, 1e-9, -0.3, 1.5])
def test_split_agrees_with_mpmath(n, offset):
    """The multiple is `n`, and the offset is within 1 ulp of mpmath's, also for an x next to a far multiple of pi."""
    # --- arrange ----------------------
    x = n * math.pi + offset
    with mpmath.workdps(60):
        expected_offset = float(mpmath.mpf(x) - n * mpmath.pi)

    # --- act --------------------------
    actual_n, actual_offset = nearest_multiple_of_pi_and_offset(x)

    # --- assert -----------------------
    assert actual_n == n
    assert abs(actual_offset - expected_offset) <= math.ulp(expected_offset)
