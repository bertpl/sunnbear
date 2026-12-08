import math

import mpmath
import pytest

from sunnbear._core.utils.math_functions import (
    regularized_incomplete_gamma,
    regularized_incomplete_gamma_complement,
)
from sunnbear._core.utils.math_functions.special_functions import incomplete_gamma

# _A_VALUES run from far below 1 to far above the 2 bounds of the asymptotic series, 20 and 200, with values next to
# each bound.
_A_VALUES = [1e-20, 1e-3, 0.05, 0.5, 1.0, 2.5, 8.0, 19.9, 20.5, 50.0, 199.0, 250.0, 1000.0, 1e5]
# For each a, _X_RATIOS give x-values as multiples of a, on both sides of a and next to it, and _X_VALUES give x-values
# on both sides of 0.5, 1 and 1.1, where the functions switch between their methods.
_X_RATIOS = [1e-3, 0.3, 0.75, 0.99, 1.0, 1.01, 1.25, 2.0, 20.0]
_X_VALUES = [1e-12, 0.2, 0.7, 1.05, 1.2]
# _ARGUMENTS holds every combination with the relative bound of its comparison. The bound is 2e-12, and 2e-11 from an
# ``a`` of 199 up: the functions then add logarithms of several thousand, and the rounding errors of those logarithms,
# up to 1e-12 each, carry over to the result.
_ARGUMENTS = [
    (a, x, 2e-11 if a >= 199.0 else 2e-12) for a in _A_VALUES for x in [a * ratio for ratio in _X_RATIOS] + _X_VALUES
]


def _mpmath_regularized_incomplete_gamma(a, x, is_complement):
    """Return ``P(a, x)``, or ``Q(a, x)`` if `is_complement`, in mpmath.

    mpmath computes ``P`` directly up to ``x = a`` and ``Q`` directly above it, and the other one as 1 minus that value:
    its series for ``P`` does not converge at a large ``x``, and each function keeps its digits where it is small.
    """
    if x <= a:
        p = mpmath.gammainc(a, 0, x, regularized=True)
        q = 1 - p
    else:
        q = mpmath.gammainc(a, x, mpmath.inf, regularized=True)
        p = 1 - q
    if is_complement:
        return q
    else:
        return p


@pytest.mark.parametrize(
    "function, is_complement",
    [(regularized_incomplete_gamma, False), (regularized_incomplete_gamma_complement, True)],
)
@pytest.mark.parametrize("a, x, relative_bound", _ARGUMENTS)
def test_regularized_incomplete_gamma_agrees_with_mpmath(function, is_complement, a, x, relative_bound):
    """Each function is within its relative bound of mpmath's value, also where that value is far in a tail."""
    # --- arrange ----------------------
    with mpmath.workdps(60):
        expected = float(_mpmath_regularized_incomplete_gamma(a, x, is_complement))

    # --- act --------------------------
    value = function(a, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=relative_bound, abs=1e-300)


@pytest.mark.parametrize(
    "a, x, expected",
    [
        (math.nan, 1.0, math.nan),
        (1.0, math.nan, math.nan),
        (-1.0, 1.0, math.nan),
        (1.0, -1.0, math.nan),
        (0.0, 0.0, math.nan),
        (0.0, 2.0, 1.0),
        (2.0, 0.0, 0.0),
        (math.inf, 2.0, 0.0),
        (math.inf, math.inf, math.nan),
        (2.0, math.inf, 1.0),
    ],
)
def test_regularized_incomplete_gamma_outside_open_domain(a, x, expected):
    """Where an argument is 0 or infinite, ``P`` is its limit there and ``Q`` is 1 minus it; both are NaN where that
    limit does not exist, and outside their domain."""
    assert regularized_incomplete_gamma(a, x) == pytest.approx(expected, abs=0.0, nan_ok=True)
    assert regularized_incomplete_gamma_complement(a, x) == pytest.approx(1.0 - expected, abs=0.0, nan_ok=True)


def test_regularized_incomplete_gamma_of_a_huge_a():
    """For an ``a`` so large that ``a*log(x)`` overflows, ``P`` is 0 and ``Q`` is 1 at an ``x`` far below ``a``."""
    assert regularized_incomplete_gamma(1e306, 1e300) == 0.0
    assert regularized_incomplete_gamma_complement(1e306, 1e300) == 1.0


@pytest.mark.parametrize("is_complement", [False, True])
def test_asymptotic_series_stops_at_its_smallest_term(is_complement):
    """The asymptotic series stops at the term that exceeds the term before it, and is then as accurate as that term.

    At ``a = 3`` and ``x = 4`` the terms start to grow before they are negligible, and the series still gives 9 digits.
    The 2 public functions use the series only for an ``a`` above 20, where no term grows.
    """
    # --- arrange ----------------------
    a, x = 3.0, 4.0
    with mpmath.workdps(40):
        expected = float(_mpmath_regularized_incomplete_gamma(a, x, is_complement))

    # --- act --------------------------
    value = incomplete_gamma._by_asymptotic_series(a, x, is_complement)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-9, abs=0.0)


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
    """`_ZETA_AT_INTEGERS` holds the Riemann zeta function at every integer from 2 up to the last integer at which it
    differs from 1 in float64."""
    # --- arrange ----------------------
    n_values = range(2, 2 + len(incomplete_gamma._ZETA_AT_INTEGERS))
    with mpmath.workdps(40):
        expected = [float(mpmath.zeta(n)) for n in n_values]
        zeta_after_table = float(mpmath.zeta(n_values[-1] + 1))

    # --- assert -----------------------
    assert list(incomplete_gamma._ZETA_AT_INTEGERS) == expected
    assert zeta_after_table == 1.0


def test_continued_fraction_skips_a_step_without_a_convergent():
    """The continued fraction of ``Q`` skips a step whose denominator is 0, and still converges.

    At ``a = 2.75`` and ``x = 0.25``, the first denominator of the recurrence is exactly 0. The 2 public functions never
    use the fraction there, because ``x`` lies below ``a``.
    """
    # --- arrange ----------------------
    a, x = 2.75, 0.25
    with mpmath.workdps(40):
        expected = float(_mpmath_regularized_incomplete_gamma(a, x, True))

    # --- act --------------------------
    value = incomplete_gamma._complement_by_continued_fraction(a, x)

    # --- assert -----------------------
    assert value == pytest.approx(expected, rel=1e-12, abs=0.0)
