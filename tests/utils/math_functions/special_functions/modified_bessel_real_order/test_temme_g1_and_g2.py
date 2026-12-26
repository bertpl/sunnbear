import mpmath
import pytest

from sunnbear._core.utils.math_functions.special_functions.modified_bessel_real_order.temme_g1_and_g2 import (
    temme_g1_and_g2,
)


@pytest.mark.parametrize("v", [0.5, -0.5, 0.3, -1.0 / 3.0, 1e-5, -1e-20])
def test_temme_g1_and_g2_agree_with_mpmath(v):
    """``g1`` and ``g2`` are within a relative error of 1e-22 of their definitions, also where the difference in the
    definition of ``g1`` cancels."""
    # --- act --------------------------
    g1, g2 = temme_g1_and_g2(v)

    # --- assert -----------------------
    with mpmath.workdps(60):
        plus, minus = mpmath.rgamma(1 + mpmath.mpf(v)), mpmath.rgamma(1 - mpmath.mpf(v))
        expected_g1, expected_g2 = (minus - plus) / (2 * mpmath.mpf(v)), (minus + plus) / 2
        assert abs(mpmath.mpf(g1.hi) + mpmath.mpf(g1.lo) - expected_g1) <= 1e-22 * abs(expected_g1)
        assert abs(mpmath.mpf(g2.hi) + mpmath.mpf(g2.lo) - expected_g2) <= 1e-22 * abs(expected_g2)
