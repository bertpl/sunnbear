"""These tests assert which predictions of the parabola `LZ1` counts as a good fit."""

import pytest

from sunnbear.solvers import LZ1


@pytest.mark.parametrize(
    "error_to_tolerance_ratio, is_good", [(0.0, True), (0.9, True), (-0.9, True), (1.1, False), (-1.1, False)]
)
@pytest.mark.parametrize("f_scale", [1.0, -1.0, 1e-200, 1e200, 1e300])  # At 1e300 and d = 1e-9, the slope overflows.
@pytest.mark.parametrize("d", [1e-9, 0.5, 1e6])
def test_a_fit_is_good_if_its_error_shifts_the_root_by_at_most_xtol(
    error_to_tolerance_ratio: float, is_good: bool, f_scale: float, d: float
):
    """A fit is good if its error is at most ``xtol`` times the slope of the line through the interval bounds, at every
    scale of ``f`` and ``x``; ``error_to_tolerance_ratio`` is the error in multiples of that tolerance."""
    # --- arrange ----------------------
    xtol = 1e-3 * d
    f1, f2 = 3.0 * f_scale, -1.0 * f_scale
    tolerance = 1e-3 * 4.0 * f_scale

    # --- act / assert -----------------
    assert LZ1._is_good_fit(error_to_tolerance_ratio * tolerance, 0.0, f1, f2, d, xtol) is is_good
