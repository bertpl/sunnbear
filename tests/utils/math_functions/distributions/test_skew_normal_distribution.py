import mpmath
import pytest

from sunnbear._core.utils.math_functions import skew_normal_cdf


def _mpmath_skew_normal_cdf_by_owens_t(y, alpha):
    """Return ``Phi(y) - 2*T(y, alpha)`` in mpmath, with Owen's T function as its defining integral.

    Left of 0 the 2 terms nearly cancel, by about ``(1 + alpha^2)*y^2/2`` natural orders of magnitude, so the precision
    grows with that amount.
    """
    y_mp, alpha_mp = mpmath.mpf(y), mpmath.mpf(alpha)
    n_digits_lost = int((1 + alpha_mp**2) * y_mp**2 / 2 / mpmath.log(10))
    with mpmath.workdps(40 + n_digits_lost):
        points = [0, min(alpha_mp, 1 / abs(y_mp)), min(alpha_mp, 4 / abs(y_mp)), alpha_mp]
        two_pi_owens_t = mpmath.quad(lambda x: mpmath.exp(-y_mp * y_mp * (1 + x * x) / 2) / (1 + x * x), points)
        return mpmath.ncdf(y_mp) - two_pi_owens_t / mpmath.pi


@pytest.mark.parametrize(
    "y, alpha",
    [(-0.05, 31.6), (-1.0, 31.6), (-5.0, 1.0), (-10.0, 3.0), (-30.0, 0.3), (-2.0, 0.1), (-0.3, 0.5)],
)
def test_skew_normal_cdf_agrees_with_owens_t_in_its_light_tail(y, alpha):
    """Left of 0 for ``alpha > 0``, where ``Phi(y) - 2*T(y, alpha)`` cancels by up to hundreds of digits in float64,
    `skew_normal_cdf` is within 1e-12 of that form in mpmath at a high precision, relatively."""
    # --- arrange ----------------------
    expected = float(_mpmath_skew_normal_cdf_by_owens_t(y, alpha))

    # --- act --------------------------
    value = skew_normal_cdf(y, alpha)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12)
