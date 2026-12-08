import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    regularized_incomplete_beta,
    regularized_incomplete_beta_complement,
)
from sunnbear._core.utils.math_functions.special_functions import incomplete_beta

# _A_AND_B_VALUES run from far below 1 to above 171.6, the largest argument at which the gamma function is finite in
# float64; above it, the functions combine their factors through logarithms.
_A_AND_B_VALUES = [0.05, 0.5, 1.0, 2.0, 7.5, 31.6, 158.0, 500.0]
# _X_VALUES reach both ends of [0, 1], and both sides of 0.95, up to which the power series is used.
_X_VALUES = [1e-12, 1e-5, 0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.96, 0.99, 1 - 1e-5, 1 - 1e-12]
# _ARGUMENTS holds every combination with the relative bound of its comparison. The bound is 2e-12, and 2e-11 where
# an argument is 500: the functions then add logarithms of gamma values of up to 5900, and the rounding errors of those
# logarithms, about 1e-12 each, carry over to the result.
_ARGUMENTS = [
    (a, b, x, 2e-11 if max(a, b) >= 500.0 else 2e-12)
    for a in _A_AND_B_VALUES
    for b in _A_AND_B_VALUES
    for x in _X_VALUES
]


@pytest.mark.parametrize(
    "function, to_mpmath_arguments",
    [
        (regularized_incomplete_beta, lambda a, b, x: (a, b, x)),
        (regularized_incomplete_beta_complement, lambda a, b, x: (b, a, 1 - x)),
    ],
)
@pytest.mark.parametrize("a, b, x, relative_bound", _ARGUMENTS)
def test_regularized_incomplete_beta_agrees_with_mpmath(function, to_mpmath_arguments, a, b, x, relative_bound):
    """Each function is within its relative bound of mpmath's value, also far in a tail.

    mpmath computes the complement as ``I_(1-x)(b, a)``, an integral from 0 with an exact ``1 - x``, so it keeps the
    complement's digits where the complement is small.
    """
    # --- arrange ----------------------
    with mpmath.workdps(60):
        mpmath_a, mpmath_b, mpmath_x = to_mpmath_arguments(a, b, mpmath.mpf(x))
        expected = float(mpmath.betainc(mpmath_a, mpmath_b, 0, mpmath_x, regularized=True))

    # --- act --------------------------
    value = function(a, b, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=relative_bound, abs=1e-300)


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
        expected = float(mpmath.betainc(a, b, 0, mpmath.mpf(x), regularized=True))
        expected_complement = float(mpmath.betainc(b, a, 0, 1 - mpmath.mpf(x), regularized=True))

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
def test_continued_fraction_skips_a_step_without_a_convergent(a, b, z, expected):
    """The continued fraction in ``x`` skips a step whose denominator or numerator is 0, and still converges.

    The expected value is ``a`` times the integral of ``t^(a-1)*(1-t)^(b-1)`` from 0 to ``z``, divided by
    ``z^a*(1-z)^b``, worked out by hand. The 2 public functions never pass these arguments to the fraction.
    """
    assert incomplete_beta._continued_fraction(a, b, z, True) == pytest.approx(expected, rel=1e-14, abs=0.0)
