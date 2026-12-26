"""`nearest_multiple_index_and_offset` returns the index n of the multiple n*spacing nearest to x, and x - n*spacing."""

import mpmath
import pytest

from sunnbear._core.utils.double_double import DD_PI, DoubleDouble
from sunnbear._core.utils.math_functions.special_functions.nearest_multiple import nearest_multiple_index_and_offset


@pytest.mark.parametrize(
    "spacing", [pytest.param(DD_PI, id="pi"), pytest.param(DoubleDouble(0.1, 5e-18), id="close to 1/10")]
)
@pytest.mark.parametrize("n", [-3, 0, 1, 7, 2**20 + 1, 2**37])
@pytest.mark.parametrize("offset_in_spacings", [0.0, 1e-9, -0.1, 0.45])
def test_nearest_multiple_index_and_offset_agrees_with_mpmath(spacing, n, offset_in_spacings):
    """The index is `n`, and the error of the offset is at most ``1e-31*|x|``, also next to a multiple far from 0."""
    # --- arrange ----------------------
    x = (n + offset_in_spacings) * spacing.hi
    with mpmath.workdps(60):
        expected_offset = x - n * (mpmath.mpf(spacing.hi) + spacing.lo)

    # --- act --------------------------
    actual_n, actual_offset = nearest_multiple_index_and_offset(x, spacing)

    # --- assert -----------------------
    assert actual_n == n
    with mpmath.workdps(60):
        assert abs(mpmath.mpf(actual_offset.hi) + actual_offset.lo - expected_offset) <= 1e-31 * abs(x)
