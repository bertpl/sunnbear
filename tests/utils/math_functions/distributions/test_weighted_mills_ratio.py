import math

import mpmath
import numba
import pytest

from sunnbear._core.utils.math_functions import normal_mills_ratio, weighted_mills_ratio


@numba.njit
def _unit_weight(s):
    """Return 1, the weight with which the weighted Mills ratio is the Mills ratio."""
    return 1.0


@numba.njit
def _exponential_weight(s, rate):
    """Return ``1 - e^(-rate*s)``, a weight that is 0 at ``s = 0``."""
    return -math.expm1(-rate * s)


# The values of z lie on both sides of `_LOWEST_Z_OF_LAGUERRE_QUADRATURE`, the threshold between the 2 quadratures.
_Z_VALUES = [0.0, 0.4, 1.7, 2.999, 3.0, 5.0, 12.0, 40.0]


@pytest.mark.parametrize("z", _Z_VALUES)
def test_weighted_mills_ratio_of_unit_weight_is_the_mills_ratio(z):
    """With the weight 1, `weighted_mills_ratio` is within 1e-14 of `normal_mills_ratio`, relatively."""
    # --- act --------------------------
    value = weighted_mills_ratio(_unit_weight, z, ())

    # --- assert -----------------------
    assert value == pytest.approx(normal_mills_ratio(z), rel=1e-14)


@pytest.mark.parametrize("z", _Z_VALUES)
@pytest.mark.parametrize("rate", [0.01, 0.5])
def test_weighted_mills_ratio_agrees_with_mpmath(z, rate):
    """With a weight that is 0 at ``s = 0``, `weighted_mills_ratio` is within 1e-14 of mpmath's integral, relatively."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        z_mp, rate_mp = mpmath.mpf(z), mpmath.mpf(rate)
        expected = float(
            mpmath.quad(
                lambda s: mpmath.exp(-z_mp * s - s * s / 2) * -mpmath.expm1(-rate_mp * s), [0, 1, 4, mpmath.inf]
            )
        )

    # --- act --------------------------
    value = weighted_mills_ratio(_exponential_weight, z, (rate,))

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14)
