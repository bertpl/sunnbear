import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import von_mises_cdf, von_mises_cdf_complement

# _KAPPA_VALUES run from the uniform distribution, at 0, to a concentration of 1000, at which the density at -pi is
# below the smallest float64.
_KAPPA_VALUES = [0.0, 0.1, 1.0, 3.16, 10.0, 31.6, 100.0, 316.0, 1000.0]
# _LOWER_HALF_X_VALUES run from the support's lower end to the mode: `-math.pi` lies 1.2e-16 inside the support, and
# the values next to 0 lie in the bulk at every concentration.
_LOWER_HALF_X_VALUES = [-math.pi, -3.14159, -3.1, -3.0, -2.5, -2.0, -1.5708, -1.2, -1.0, -0.7, -0.3, -0.1, -0.03, -0.01]
_LOWER_HALF_X_VALUES += [-1e-3, -1e-6, -1e-12, 0.0]


def _mpmath_cdf_at_or_below_mode(x, kappa):
    """Return the von Mises CDF at ``-pi <= x <= 0`` in mpmath.

    The CDF is the density at ``x`` times the integral of the density's ratio to that value. The integral runs over the
    distance ``u`` below ``x``. It is split at a sequence of values of ``u``, each twice the one before, because the
    ratio falls to 0 within a short distance at a large concentration.
    """
    kappa_mp, x_mp = mpmath.mpf(kappa), mpmath.mpf(x)
    exponent_fall_rate = max(math.sqrt(kappa), kappa * abs(math.sin(x)), 1.0)
    distance_to_lower_end = mpmath.pi + x_mp
    distances = [
        mpmath.mpf(2.0**j / exponent_fall_rate)
        for j in range(-2, 14)
        if 2.0**j / exponent_fall_rate < float(distance_to_lower_end)
    ]
    ratio_integral = mpmath.quad(
        lambda u: mpmath.exp(kappa_mp * (mpmath.cos(x_mp - u) - mpmath.cos(x_mp))),
        [mpmath.mpf(0), *distances, distance_to_lower_end],
        maxdegree=10,
    )
    ratio_to_mode_integral = 2 * mpmath.pi * mpmath.besseli(0, kappa_mp) * mpmath.exp(-kappa_mp)
    return mpmath.exp(kappa_mp * (mpmath.cos(x_mp) - 1)) * ratio_integral / ratio_to_mode_integral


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
        expected = float(_mpmath_cdf_at_or_below_mode(x, kappa))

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
    """The CDF is exactly 1/2 at the mode, 0 below ``-pi`` and 1 above ``pi``, also at a huge concentration."""
    assert von_mises_cdf(0.0, kappa) == 0.5
    assert von_mises_cdf(-4.0, kappa) == 0.0
    assert von_mises_cdf(4.0, kappa) == 1.0
    assert von_mises_cdf_complement(4.0, kappa) == 0.0


@pytest.mark.parametrize("function", [von_mises_cdf, von_mises_cdf_complement])
@pytest.mark.parametrize("x, kappa", [(math.nan, 1.0), (0.5, math.nan), (0.5, -1.0), (0.5, math.inf)])
def test_von_mises_cdf_is_nan_for_invalid_arguments(function, x, kappa):
    """Each function returns NaN for a NaN ``x``, and for a ``kappa`` that is NaN, negative or infinite."""
    assert math.isnan(function(x, kappa))
