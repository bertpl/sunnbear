import mpmath
import pytest

from sunnbear._core.utils.double_double import DoubleDouble
from sunnbear._core.utils.math_functions.special_functions.hardy_z.riemann_siegel_theta import (
    riemann_siegel_theta_and_remainder,
)


@pytest.mark.parametrize("t", [14.0, 17.8455995, 50.0, 1e3, 1e5, 2.0**21])
def test_theta_and_its_remainder_agree_with_mpmath(t):
    """The absolute errors of ``theta(t)`` and of its remainder are at most 5e-19, also next to the root of ``theta``
    near 17.85, plus 1e-30 of the value of ``theta``."""
    with mpmath.workdps(50):
        # --- arrange ------------------
        t_dd = DoubleDouble(t, 1e-17 * t)
        t_exact = mpmath.mpf(t_dd.hi) + mpmath.mpf(t_dd.lo)
        expected_theta = mpmath.siegeltheta(t_exact)
        leading_terms = t_exact / 2 * mpmath.log(t_exact / (2 * mpmath.pi)) - t_exact / 2 - mpmath.pi / 8

        # --- act ----------------------
        theta, remainder = riemann_siegel_theta_and_remainder(t_dd)

        # --- assert -------------------
        assert abs(mpmath.mpf(theta.hi) + theta.lo - expected_theta) <= 5e-19 + 1e-30 * abs(expected_theta)
        assert abs(mpmath.mpf(remainder) - (expected_theta - leading_terms)) <= 5e-19
