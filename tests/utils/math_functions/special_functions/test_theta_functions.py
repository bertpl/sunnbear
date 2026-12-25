"""`jacobi_theta_1` agrees with mpmath, also next to its zeros and for an x many periods away from 0."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import jacobi_theta_1


def _mpmath_jacobi_theta_1(x: float, q: float) -> mpmath.mpf:
    """Return ``theta_1(x, q)``, with enough digits for the cancellation in mpmath's series at a nome close to 1."""
    n_digits_of_cancellation = math.pi**2 / (-math.log(q) * math.log(10.0))
    with mpmath.workdps(int(40 + n_digits_of_cancellation)):
        return mpmath.jtheta(1, mpmath.mpf(x), mpmath.mpf(q))


# The nomes lie on both sides of exp(-pi) = 0.0432, where `jacobi_theta_1` switches from a Fourier series to a sum of
# Gaussian functions, and reach both ends of the range.
@pytest.mark.parametrize("q", [1e-6, 0.04, 0.0432, 0.0433, 0.5, 0.9, 0.99])
@pytest.mark.parametrize("n_half_periods", [0, -1, 2, 5, 2**31])
def test_jacobi_theta_1_agrees_with_mpmath(q, n_half_periods):
    """`jacobi_theta_1` has a relative error of at most 1e-12 against mpmath, both next to a zero and next to a peak."""
    # --- arrange / act / assert -------
    for offset in (-1.5, -0.4, -1e-9, 1e-9, 0.01, 0.8, 1.57):
        x = n_half_periods * math.pi + offset
        expected = _mpmath_jacobi_theta_1(x, q)
        assert abs(jacobi_theta_1(x, q) - expected) <= 1e-12 * abs(expected), x


@pytest.mark.parametrize("q", [0.01, 0.5, 0.99])
def test_jacobi_theta_1_is_0_at_0(q):
    """`jacobi_theta_1` is exactly 0 at its zero ``x = 0``, the only one that is a float64."""
    assert jacobi_theta_1(0.0, q) == 0.0


@pytest.mark.parametrize(
    "x, q", [(1.0, 0.0), (1.0, -0.5), (1.0, 0.995), (1.1e12, 0.5), (math.nan, 0.5), (1.0, math.nan)]
)
def test_jacobi_theta_1_is_nan_outside_its_range(x, q):
    """`jacobi_theta_1` is NaN for a nome outside ``(0, 0.99]``, for ``|x|`` above 1e12, and for NaN."""
    assert math.isnan(jacobi_theta_1(x, q))
