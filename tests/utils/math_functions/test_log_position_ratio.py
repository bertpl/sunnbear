"""`log_position_ratio` computes ``log(y/r)`` with full precision, also next to ``y = r``."""

import mpmath
import pytest

from sunnbear._core.utils.math_functions import log_position_ratio


@pytest.mark.parametrize("offset", [1e-12, -0.1, 0.4, 2.0, -0.9])
def test_log_position_ratio_agrees_with_the_exact_logarithm(offset):
    """`log_position_ratio` is within 1e-14 of ``log(y/r)``, relatively, next to the root and far from it."""
    # --- arrange ----------------------
    r = 1.0
    y = r + offset
    with mpmath.workdps(40):
        expected = float(mpmath.log(mpmath.mpf(y) / r))

    # --- act / assert -----------------
    assert log_position_ratio(y, offset, r) == pytest.approx(expected, rel=1e-14)
