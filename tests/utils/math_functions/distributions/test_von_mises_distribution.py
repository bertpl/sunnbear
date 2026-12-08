import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import von_mises_cdf, von_mises_cdf_complement
from tests.utils.math_functions.distributions.mpmath_cdf_differences import mpmath_von_mises_cdf_at_or_below_mode

# _KAPPA_VALUES run from the uniform distribution, at 0, to a concentration of 1000, at which the density at -pi is
# below the smallest float64.
_KAPPA_VALUES = [0.0, 0.1, 1.0, 3.16, 10.0, 31.6, 100.0, 316.0, 1000.0]
# _LOWER_HALF_X_VALUES run from the support's lower end to the mode: `-math.pi` lies 1.2e-16 inside the support, and
# the values next to 0 lie in the bulk at every concentration.
_LOWER_HALF_X_VALUES = [-math.pi, -3.14159, -3.1, -3.0, -2.5, -2.0, -1.5708, -1.2, -1.0, -0.7, -0.3, -0.1, -0.03, -0.01]
_LOWER_HALF_X_VALUES += [-1e-3, -1e-6, -1e-12, 0.0]


@pytest.mark.parametrize("kappa", _KAPPA_VALUES)
@pytest.mark.parametrize("x", _LOWER_HALF_X_VALUES)
def test_von_mises_cdf_agrees_with_mpmath_in_both_tails(x, kappa):
    """The CDF at ``x <= 0`` and the complement at ``-x`` are within 1e-12 of mpmath's value, relatively.

    The 2 values are equal by the density's symmetry, and each is the smaller of the CDF and its complement at that
    argument: far in a tail, a CDF value of 1e-270 is still within 1e-12 of mpmath's value, relatively. The density's
    exponent is about -620 there, so each rounding error of 1e-16 in it weighs 620 times in the CDF.
    """
    # --- arrange ----------------------
    with mpmath.workdps(50):
        expected = float(mpmath_von_mises_cdf_at_or_below_mode(x, kappa))

    # --- act --------------------------
    cdf = von_mises_cdf(x, kappa)
    complement = von_mises_cdf_complement(-x, kappa)

    # --- assert -----------------------
    assert cdf == pytest.approx(expected, rel=1e-12, abs=1e-300)
    assert complement == cdf


@pytest.mark.parametrize("kappa", [0.0, 1.0, 31.6, 316.0])
@pytest.mark.parametrize("x", [0.01, 0.3, 1.0, 2.0, 3.1])
def test_von_mises_cdf_above_the_mode_is_1_minus_the_cdf_at_minus_x(x, kappa):
    """Above the mode, the CDF is 1 minus the CDF at ``-x``."""
    assert von_mises_cdf(x, kappa) == 1.0 - von_mises_cdf(-x, kappa)


@pytest.mark.parametrize("kappa", [0.0, 2.5, 316.0, 1e300])
def test_von_mises_cdf_at_the_mode_and_outside_the_support(kappa):
    """The CDF is within 4e-16 of 1/2 at the mode and rises across it, is 0 below ``-pi`` and 1 above ``pi``, also at
    a huge concentration."""
    assert von_mises_cdf(0.0, kappa) == pytest.approx(0.5, abs=4e-16)
    assert von_mises_cdf(-1e-300, kappa) <= von_mises_cdf(1e-300, kappa)
    assert von_mises_cdf(-4.0, kappa) == 0.0
    assert von_mises_cdf(4.0, kappa) == 1.0
    assert von_mises_cdf_complement(4.0, kappa) == 0.0


@pytest.mark.parametrize("function", [von_mises_cdf, von_mises_cdf_complement])
@pytest.mark.parametrize("x, kappa", [(math.nan, 1.0), (0.5, math.nan), (0.5, -1.0), (0.5, math.inf)])
def test_von_mises_cdf_is_nan_for_invalid_arguments(function, x, kappa):
    """Each function returns NaN for a NaN ``x``, and for a ``kappa`` that is NaN, negative or infinite."""
    assert math.isnan(function(x, kappa))
