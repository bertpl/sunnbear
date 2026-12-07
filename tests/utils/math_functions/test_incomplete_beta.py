import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    incomplete_beta,
    regularized_incomplete_beta,
    regularized_incomplete_beta_complement,
)

# _A_AND_B_VALUES run from far below 1 to above 171.6, from where the functions combine their factors through
# logarithms.
_A_AND_B_VALUES = [0.05, 0.5, 1.0, 2.0, 7.5, 31.6, 158.0, 500.0]
# _X_VALUES reach both ends of [0, 1], and both sides of 0.95, up to which the power series is used.
_X_VALUES = [1e-12, 1e-5, 0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.96, 0.99, 1 - 1e-5, 1 - 1e-12]
_ARGUMENTS = [(a, b, x) for a in _A_AND_B_VALUES for b in _A_AND_B_VALUES for x in _X_VALUES]


def _mpmath_incomplete_beta(a, b, x):
    """Return ``I_x(a, b)`` in mpmath, as the integral from 0 to ``x``, which keeps its digits where it is small."""
    return mpmath.betainc(a, b, 0, x, regularized=True)


@pytest.mark.parametrize("a, b, x", _ARGUMENTS)
def test_regularized_incomplete_beta_agrees_with_mpmath(a, b, x):
    """`regularized_incomplete_beta` is within 2e-12 of mpmath's value, relatively, also far in the lower tail."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(_mpmath_incomplete_beta(a, b, mpmath.mpf(x)))

    # --- act --------------------------
    value = regularized_incomplete_beta(a, b, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=2e-12, abs=1e-300)


@pytest.mark.parametrize("a, b, x", _ARGUMENTS)
def test_regularized_incomplete_beta_complement_agrees_with_mpmath(a, b, x):
    """`regularized_incomplete_beta_complement` is within 2e-12 of mpmath's value, relatively, also far in the upper
    tail.

    mpmath computes the complement from the other end, as ``I_(1-x)(b, a)`` with an exact ``1 - x``.
    """
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(_mpmath_incomplete_beta(b, a, 1 - mpmath.mpf(x)))

    # --- act --------------------------
    value = regularized_incomplete_beta_complement(a, b, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=2e-12, abs=1e-300)


@pytest.mark.parametrize("function", [regularized_incomplete_beta, regularized_incomplete_beta_complement])
@pytest.mark.parametrize(
    "a, b, x",
    [
        (math.nan, 1.0, 0.5),
        (1.0, math.nan, 0.5),
        (1.0, 1.0, math.nan),
        (0.0, 1.0, 0.5),
        (1.0, -2.0, 0.5),
        (1.0, 1.0, -0.1),
        (1.0, 1.0, 1.1),
    ],
)
def test_regularized_incomplete_beta_is_nan_outside_its_domain(function, a, b, x):
    """Each function returns NaN for a NaN argument, for ``a`` or ``b`` of 0 or less, and for ``x`` outside [0, 1]."""
    assert math.isnan(function(a, b, x))


@pytest.mark.parametrize("a, b", [(0.5, 0.5), (3.0, 0.2), (200.0, 7.0)])
def test_regularized_incomplete_beta_at_the_ends_of_the_interval(a, b):
    """``I_x(a, b)`` is exactly 0 at ``x = 0`` and 1 at ``x = 1``, and its complement the reverse."""
    assert regularized_incomplete_beta(a, b, 0.0) == 0.0
    assert regularized_incomplete_beta(a, b, 1.0) == 1.0
    assert regularized_incomplete_beta_complement(a, b, 0.0) == 1.0
    assert regularized_incomplete_beta_complement(a, b, 1.0) == 0.0


@pytest.mark.parametrize("a, b, x", [(1e7, 2.0, 0.9999998), (3.0, 2e7, 1e-7), (1e7, 0.5, 1 - 1e-7)])
def test_regularized_incomplete_beta_of_a_huge_argument(a, b, x):
    """For an ``a`` or ``b`` of 1e7, each function is still within 1e-8 of mpmath's value, relatively."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(_mpmath_incomplete_beta(a, b, mpmath.mpf(x)))
        expected_complement = float(_mpmath_incomplete_beta(b, a, 1 - mpmath.mpf(x)))

    # --- act --------------------------
    value = regularized_incomplete_beta(a, b, x)
    complement = regularized_incomplete_beta_complement(a, b, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-8, abs=0.0)
    assert complement == pytest.approx(expected_complement, rel=1e-8, abs=0.0)


def test_regularized_incomplete_beta_underflows_to_0():
    """``I_x(a, b)`` is 0 where its value lies below the smallest float64, and its complement is then just below 1."""
    assert regularized_incomplete_beta(1e7, 0.5, 0.5) == 0.0
    assert regularized_incomplete_beta_complement(1e7, 0.5, 0.5) == math.nextafter(1.0, 0.0)


@pytest.mark.parametrize(
    "a, b, z, expected",
    [
        # the denominator of the first step is exactly 0
        (1.0, 2.0, 0.75, 10.0),
        # the numerator of the first step is exactly 0; b lies outside the domain of the 2 public functions
        (1.0, -11.0, 0.5, 2047 / 11264),
    ],
)
def test_continued_fraction_goes_on_past_a_step_without_a_convergent(a, b, z, expected):
    """The continued fraction in ``x`` skips a step whose denominator or numerator is 0, and still converges.

    The expected value is ``a`` times the integral of ``t^(a-1)*(1-t)^(b-1)`` from 0 to ``z``, divided by
    ``z^a*(1-z)^b``, worked out by hand. The 2 public functions never pass these arguments to the fraction.
    """
    assert incomplete_beta._continued_fraction(a, b, z, True) == pytest.approx(expected, rel=1e-14, abs=0.0)
