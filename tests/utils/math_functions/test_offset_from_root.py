"""`offset_from_root` computes the signed offset of x from a formula's root with full precision."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import offset_from_root


@pytest.mark.parametrize("r, shift", [(0.1, -0.07), (-31.6, 0.05), (2.5, 1e-17), (-0.3, 0.29999), (100.0, -250.0)])
@pytest.mark.parametrize("n_floats_from_root", [-3, -1, 0, 1, 3, 10_000])
def test_offset_from_root_is_the_exact_offset_rounded_once(r, shift, n_floats_from_root):
    """`offset_from_root` equals ``x - shift - r`` computed exactly and rounded once, at x-values a few floats from the
    root ``r + shift``, also where ``|r + shift|`` is smaller than ``|r|``."""
    # --- arrange ----------------------
    x = r + shift
    direction = math.inf if n_floats_from_root > 0 else -math.inf
    for _ in range(abs(n_floats_from_root)):
        x = math.nextafter(x, direction)
    with mpmath.workdps(60):
        expected = float(mpmath.mpf(x) - mpmath.mpf(shift) - mpmath.mpf(r))

    # --- act --------------------------
    value = offset_from_root(x, shift, r)

    # --- assert -----------------------
    assert value == expected
