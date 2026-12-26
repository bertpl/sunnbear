import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import gumbel_quantile


@pytest.mark.parametrize(
    "p", [5e-324, 2.0**-1000, 1e-20, 0.01, 0.25, math.exp(-1.0), 0.5, 0.99, 1.0 - 2.0**-30, 1.0 - 2.0**-53]
)
def test_gumbel_quantile_agrees_with_mpmath(p):
    """`gumbel_quantile` is within 1e-15 of mpmath's ``-log(-log(p))``, or within a relative 1e-15 where the quantile is
    larger than 1."""
    # --- arrange ----------------------
    with mpmath.workdps(50):
        expected = float(-mpmath.log(-mpmath.log(mpmath.mpf(p))))

    # --- act --------------------------
    quantile = gumbel_quantile(p)

    # --- assert -----------------------
    assert quantile == pytest.approx(expected, rel=1e-15, abs=1e-15)
