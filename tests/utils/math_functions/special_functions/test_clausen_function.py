"""`clausen_function` agrees with mpmath, also next to its zeros and for an x many periods away from 0."""

import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import clausen_function


# mpmath computes the Clausen function slowly, so the test takes few x-values per order.
@pytest.mark.parametrize("s", [1.1, 1.5, 2.0, 2.0 + 1e-7, 2.9, 4.0])
@pytest.mark.parametrize("n_half_periods", [0, -1, 2, 2**21 + 1])
def test_clausen_function_agrees_with_mpmath(s, n_half_periods):
    """`clausen_function` has a relative error of at most 1e-13, both next to a zero and halfway between 2 zeros."""
    # --- arrange / act / assert -------
    for offset in (-1.5, -1e-9, 0.01, 0.8):
        x = n_half_periods * math.pi + offset
        with mpmath.workdps(40):
            expected = mpmath.clsin(s, x)
            assert abs(clausen_function(x, s) - expected) <= 1e-13 * abs(expected), x


@pytest.mark.parametrize("x", [1e-9, 1.0, math.pi, 6.0])
def test_clausen_function_of_order_1_is_a_sawtooth(x):
    """At ``s = 1``, the function is ``(pi - x)/2`` between its jumps at 0 and ``2*pi``."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float((mpmath.pi - mpmath.mpf(x)) / 2)

    # --- act / assert -----------------
    assert clausen_function(x, 1.0) == pytest.approx(expected, rel=1e-13)


@pytest.mark.parametrize("s", [1.0, 1.1, 2.0, 4.0])
def test_clausen_function_has_the_right_sign_extremely_close_to_0(s):
    """The function is exactly 0 at 0, and has the sign of x down to where the square of ``sin(x/2)`` underflows."""
    # --- act / assert -----------------
    assert clausen_function(0.0, s) == 0.0
    for x in (1e-20, 1e-160, 1e-200):
        assert clausen_function(x, s) > 0.0
        assert clausen_function(-x, s) < 0.0


@pytest.mark.parametrize("x, s", [(1.0, 0.9), (1.0, 4.1), (1.1e12, 2.0), (math.nan, 2.0), (1.0, math.nan)])
def test_clausen_function_is_nan_outside_its_range(x, s):
    """`clausen_function` is NaN for an order outside ``[1, 4]``, for ``|x|`` above 1e12, and for NaN."""
    assert math.isnan(clausen_function(x, s))
