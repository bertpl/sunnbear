import math

import mpmath
import pytest
from scipy import special

from sunnbear._core.utils.math_functions import (
    incomplete_gamma,
    regularized_incomplete_gamma,
    regularized_incomplete_gamma_complement,
)

# _A_VALUES run from far below 1 to far above the 2 bounds of the asymptotic series, 20 and 200, with values next to
# each bound.
_A_VALUES = [1e-20, 1e-3, 0.05, 0.5, 1.0, 2.5, 8.0, 19.9, 20.5, 50.0, 199.0, 250.0, 1000.0, 1e5]
# For each a, _X_RATIOS give x-values as multiples of a, on both sides of a and next to it, and _X_VALUES give x-values
# on both sides of 0.5, 1 and 1.1, where the functions switch between their methods.
_X_RATIOS = [1e-3, 0.3, 0.75, 0.99, 1.0, 1.01, 1.25, 2.0, 20.0]
_X_VALUES = [1e-12, 0.2, 0.7, 1.05, 1.2]
_A_AND_X_VALUES = [(a, x) for a in _A_VALUES for x in [a * ratio for ratio in _X_RATIOS] + _X_VALUES]


@pytest.mark.parametrize(
    "function, scipy_function",
    [
        (regularized_incomplete_gamma, special.gammainc),
        (regularized_incomplete_gamma_complement, special.gammaincc),
    ],
)
@pytest.mark.parametrize("a, x", _A_AND_X_VALUES)
def test_regularized_incomplete_gamma_agrees_with_scipy(function, scipy_function, a, x):
    """Each function is within 1e-12 of SciPy's value, relatively, also where that value is far in a tail."""
    # --- arrange ----------------------
    expected = float(scipy_function(a, x))

    # --- act --------------------------
    value = function(a, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12, abs=1e-300)


@pytest.mark.parametrize(
    "function, scipy_function",
    [
        (regularized_incomplete_gamma, special.gammainc),
        (regularized_incomplete_gamma_complement, special.gammaincc),
    ],
)
@pytest.mark.parametrize(
    "a, x",
    [
        (math.nan, 1.0),
        (1.0, math.nan),
        (-1.0, 1.0),
        (1.0, -1.0),
        (0.0, 0.0),
        (0.0, 2.0),
        (2.0, 0.0),
        (math.inf, 2.0),
        (math.inf, math.inf),
        (2.0, math.inf),
    ],
)
def test_regularized_incomplete_gamma_at_domain_edge(function, scipy_function, a, x):
    """Each function returns SciPy's value where an argument is 0 or infinite, and NaN outside its domain."""
    # --- arrange ----------------------
    expected = float(scipy_function(a, x))

    # --- act --------------------------
    value = function(a, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=0.0, abs=0.0, nan_ok=True)


def test_regularized_incomplete_gamma_of_a_huge_a():
    """For an ``a`` so large that ``a*log(x)`` overflows, ``P`` is 0 and ``Q`` is 1 at an ``x`` far below ``a``."""
    assert regularized_incomplete_gamma(1e306, 1e300) == 0.0
    assert regularized_incomplete_gamma_complement(1e306, 1e300) == 1.0


@pytest.mark.parametrize("is_complement, scipy_function", [(False, special.gammainc), (True, special.gammaincc)])
def test_asymptotic_series_stops_at_its_smallest_term(is_complement, scipy_function):
    """The asymptotic series stops at the term that exceeds the term before it, and is then as accurate as that term.

    At ``a = 3`` and ``x = 4`` the terms start to grow before they are negligible, and the series still gives 9 digits.
    The 2 public functions use the series only for an ``a`` above 20, where no term grows.
    """
    # --- arrange ----------------------
    a, x = 3.0, 4.0
    expected = float(scipy_function(a, x))

    # --- act --------------------------
    value = incomplete_gamma._by_asymptotic_series(a, x, is_complement)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-9, abs=0.0)


@pytest.mark.parametrize("x", [-0.9, -0.5, -0.3, -1e-9, 0.0, 1e-9, 0.3, 0.5, 4.0])
def test_log1p_minus_argument_agrees_with_mpmath(x):
    """`_log1p_minus_argument` is within 1e-15 of mpmath's value, relatively, on both sides of its switch at 0.5."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath.log1p(mpmath.mpf(x)) - mpmath.mpf(x))

    # --- act --------------------------
    value = incomplete_gamma._log1p_minus_argument(x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-15, abs=0.0)


@pytest.mark.parametrize("x", [-0.5, -0.3, -1e-12, 0.0, 1e-12, 0.5, 0.7, 1.0, 1.3, 1.5, 6.0])
def test_log_gamma_1p_agrees_with_mpmath(x):
    """`_log_gamma_1p` is within 4e-15 of mpmath's value, relatively, next to its zeros at 0 and 1 and far from them."""
    # --- arrange ----------------------
    with mpmath.workdps(40):
        expected = float(mpmath.loggamma(1 + mpmath.mpf(x)))

    # --- act --------------------------
    value = incomplete_gamma._log_gamma_1p(x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=4e-15, abs=0.0)


def test_zeta_at_integers_are_mpmath_values():
    """`_ZETA_AT_INTEGERS` holds the Riemann zeta function at every integer from 2 up to the last one below which it
    differs from 1 in float64."""
    # --- arrange ----------------------
    n_values = range(2, 2 + len(incomplete_gamma._ZETA_AT_INTEGERS))
    with mpmath.workdps(40):
        expected = [float(mpmath.zeta(n)) for n in n_values]
        zeta_after_table = float(mpmath.zeta(n_values[-1] + 1))

    # --- assert -----------------------
    assert list(incomplete_gamma._ZETA_AT_INTEGERS) == expected
    assert zeta_after_table == 1.0


def test_continued_fraction_skips_a_denominator_of_0():
    """The continued fraction of ``Q`` goes on past a step whose denominator is 0, and still converges.

    At ``a = 2.75`` and ``x = 0.25``, the first denominator of the recurrence is exactly 0. The 2 public functions never
    use the fraction there, because ``x`` lies below ``a``.
    """
    # --- arrange ----------------------
    a, x = 2.75, 0.25
    expected = float(special.gammaincc(a, x))

    # --- act --------------------------
    value = incomplete_gamma._complement_by_continued_fraction(a, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12, abs=0.0)
