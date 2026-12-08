import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import owens_t
from sunnbear._core.utils.math_functions.distributions import owens_t_function

# _H_VALUES and _A_VALUES reach every region of the table that picks the method: they lie on both sides of each bound
# of a region along h, and of most bounds along a. _A_VALUES also holds values of a above 1, which the function maps to
# 1/a.
_H_VALUES = [0.0, 0.01, 0.05, 0.08, 0.1, 0.2, 0.3, 0.5, 1.0, 1.65, 2.0, 2.35, 3.0, 3.38, 4.0, 5.0, 8.0, 12.0, 38.0]
_A_VALUES = [0.0, 0.01, 0.05, 0.1, 0.2, 0.4, 0.7, 0.95, 0.999995, 1.0, 1.5, 3.0, 10.0, 31.6, 1e3]


def _mpmath_owens_t(h, a):
    """Return Owen's T function in mpmath, by quadrature of the integral that defines it.

    The integrand falls to 0 within a distance of ``1/h`` or of 1, far below a large ``a``. The integral is therefore
    split at a sequence of points, each twice the one before, up to ``a``.
    """
    h_mp, a_mp = mpmath.mpf(h), mpmath.mpf(a)
    points = [mpmath.mpf(0), *(a_mp / 2**k for k in range(20, -1, -1))]
    integral = mpmath.quad(
        lambda x: mpmath.exp(-h_mp * h_mp * (1 + x * x) / 2) / (1 + x * x),
        points,
        maxdegree=10,
    )
    return integral / (2 * mpmath.pi)


@pytest.mark.parametrize("h", _H_VALUES)
@pytest.mark.parametrize("a", _A_VALUES)
def test_owens_t_agrees_with_mpmath(h, a):
    """`owens_t` is within 1e-12 of mpmath's value, relatively, in every region of its method table.

    Far in a tail, a rounding error of 1e-16 in the argument of ``erfc`` weighs ``2*x^2`` times in its value, which is
    300 times at ``h = 12``.
    """
    # --- arrange ----------------------
    with mpmath.workdps(50):
        expected = float(_mpmath_owens_t(h, a))

    # --- act --------------------------
    value = owens_t(h, a)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12, abs=1e-300)


@pytest.mark.parametrize("h, a", [(1.0, 0.5), (0.3, 1.0), (2.0, 3.0), (7.0, 40.0)])
def test_owens_t_is_even_in_h_and_odd_in_a(h, a):
    """`owens_t` has the same value at ``-h`` as at ``h``, and the opposite value at ``-a``."""
    assert owens_t(-h, a) == owens_t(h, a)
    assert owens_t(h, -a) == -owens_t(h, a)
    assert owens_t(-h, -a) == -owens_t(h, a)


@pytest.mark.parametrize("h", [0.0, 0.5, 3.0])
def test_owens_t_of_an_infinite_a(h):
    """At an infinite ``a``, `owens_t` is half the upper tail of the normal distribution at ``h``, with the sign of
    ``a``."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath.ncdf(-h) / 2)

    # --- act --------------------------
    value = owens_t(h, math.inf)
    value_at_minus_infinity = owens_t(h, -math.inf)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-14, abs=0.0)
    assert value_at_minus_infinity == -value


@pytest.mark.parametrize("a", [0.0, 0.5, 2.0, math.inf])
def test_owens_t_of_an_infinite_h_is_0(a):
    """At an infinite ``h``, `owens_t` is 0 for every ``a``."""
    assert owens_t(math.inf, a) == 0.0
    assert owens_t(-math.inf, a) == 0.0


@pytest.mark.parametrize("h, a", [(math.nan, 1.0), (1.0, math.nan), (math.nan, math.nan)])
def test_owens_t_of_a_nan_argument_is_nan(h, a):
    """`owens_t` returns NaN where an argument is NaN."""
    assert math.isnan(owens_t(h, a))


def test_method_6_at_a_of_1_is_the_closed_form():
    """At ``a = 1``, method 6 has no correction term and returns the closed form ``Phi(h)*(1 - Phi(h))/2``.

    `owens_t` uses the closed form itself at ``a = 1``, so it never calls method 6 there.
    """
    # --- arrange ----------------------
    h = 0.7
    upper_tail = 0.5 * math.erfc(h / math.sqrt(2.0))

    # --- act --------------------------
    value = owens_t_function._t6(h, 1.0)

    # --- assert -----------------------
    assert value == pytest.approx(upper_tail * (1.0 - upper_tail) / 2.0, rel=1e-15, abs=0.0)
