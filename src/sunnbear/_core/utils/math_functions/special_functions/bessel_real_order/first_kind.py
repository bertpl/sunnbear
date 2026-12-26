"""This module holds the Bessel function of the 1st kind of real order, ``J_nu(x)``, and 2 functions built on it.

`bessel_jv` computes ``J_nu(x)`` in 1 of 3 regimes, depending on ``x``:

- **power series,** for ``x^2 <= nu + 1``: the series of DLMF 10.2.2 in float64, whose terms shrink from the first
  one, so nothing cancels;
- **Hankel's expansion,** from `hankel_min_x` on;
- **Miller's backward recurrence,** in between.

`bessel_jv_difference` computes ``J_nu(r + offset) - J_nu(r)`` without cancellation next to ``offset = 0``, from the
Taylor series of ``J_nu`` about ``r``, whose coefficients Bessel's differential equation (DLMF 10.2.1) gives from
``J_nu(r)`` and ``J_nu'(r)``. `bessel_jv_of_sum` computes ``J_nu(r + offset)`` without rounding ``r + offset`` to a
float64, as ``J_nu(r)`` plus the same series.

`bessel_jv` takes 0.2 to 6 microseconds per value.

The formulas are those of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/10).
"""

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble
from sunnbear._core.utils.math_functions.special_functions.gamma import reciprocal_gamma_of_sum

from .argument_limits import LARGEST_ORDER, LARGEST_X
from .hankel_expansion import bessel_by_hankel_expansion, hankel_min_x
from .miller_recurrence import miller_recurrence_values, normalize_miller_value

# The Taylor series of J_nu about r is summed only where |offset| <= r/4 and |offset| <= 2: the cap of 2 keeps its
# largest term, about |offset|^k/k! times the size of J_nu, close to the sum, so its terms do not cancel. The series of
# J_nu about r converges for |offset| < r, because the only finite singularity of Bessel's equation lies at 0; rounding
# errors in its coefficients grow as (|offset|/r)^k, so a quarter of r keeps them small.
_SERIES_MAX_RELATIVE_OFFSET = 0.25
_SERIES_MAX_OFFSET = 2.0
# The series stops once its last `_SERIES_N_SMALL_TERMS` terms are each below `_SERIES_TOLERANCE` times the sum: each
# coefficient depends on the 4 coefficients before it, so a single small term does not end the series.
_SERIES_N_SMALL_TERMS = 4
_SERIES_TOLERANCE = 2.0**-60


@numba.njit
def bessel_jv(nu: float, x: float) -> float:
    """Return ``J_nu(x)`` for a real order ``nu`` from 0 to 20, within 6 ulps, also next to its zeros.

    Closer to a zero than a relative distance of 1e-12, the absolute error stays below 1e-25, and the sign is right.

    The function is defined for ``x >= 0``, and for a negative ``x`` at an integer order, where
    ``J_n(-x) = (-1)^n*J_n(x)``. It returns NaN for a negative ``x`` at another order, for an order outside
    ``[0, 20]``, for ``|x|`` above 1e12, where its accuracy is not verified, and for NaN.
    """
    if not (0.0 <= nu <= LARGEST_ORDER and abs(x) <= LARGEST_X) or (x < 0.0 and nu != math.floor(nu)):
        return math.nan
    elif x < 0.0 and 0.5 * nu != math.floor(0.5 * nu):
        return -_bessel_jv_of_nonnegative_x(nu, -x)
    else:
        return _bessel_jv_of_nonnegative_x(nu, abs(x))


@numba.njit
def bessel_jv_difference(nu: float, offset: float, r: float) -> float:
    """Return ``J_nu(r + offset) - J_nu(r)`` for ``r > 0``, with full precision, also next to ``offset = 0``.

    The difference keeps its relative accuracy, about 1e-15, as long as ``J_nu'(r)`` is not close to 0, that is, as
    long as ``r`` does not lie next to an extremum of ``J_nu``:

    - where ``|offset|`` is at most ``r/4`` and at most 2, the function sums the Taylor series of ``J_nu`` about ``r``,
      without its constant term;
    - elsewhere, the result is the difference of the 2 values of ``J_nu``.

    The result is NaN where `bessel_jv` is NaN at ``r`` or ``r + offset``, where ``r`` is not positive, and where
    ``offset`` is NaN.
    """
    if not (0.0 <= nu <= LARGEST_ORDER and 0.0 < r <= LARGEST_X and r + offset <= LARGEST_X):
        return math.nan
    elif _is_within_taylor_series_range(offset, r):
        return _bessel_jv_and_difference_by_taylor_series(nu, offset, r)[1]
    else:
        return bessel_jv(nu, r + offset) - bessel_jv(nu, r)


@numba.njit
def bessel_jv_of_sum(nu: float, offset: float, r: float) -> float:
    """Return ``J_nu(r + offset)`` for ``r > 0``, without rounding ``r + offset`` to a float64.

    - where ``|offset|`` is at most ``r/4`` and at most 2, the result is ``J_nu(r)`` plus the Taylor series that
      `bessel_jv_difference` sums; so, with ``r`` the float64 nearest to a zero of ``J_nu``, the result has the right
      sign and an absolute error below 1e-25, as `bessel_jv` has next to a zero, also where ``r + offset`` lies closer
      to the zero than the spacing of the floats there;
    - elsewhere, the result is `bessel_jv` at the float64 nearest to ``r + offset``.

    The result is NaN where `bessel_jv` is NaN at ``r`` or ``r + offset``, where ``r`` is not positive, and where
    ``offset`` is NaN.
    """
    if not (0.0 <= nu <= LARGEST_ORDER and 0.0 < r <= LARGEST_X and r + offset <= LARGEST_X):
        return math.nan
    elif _is_within_taylor_series_range(offset, r):
        j, difference = _bessel_jv_and_difference_by_taylor_series(nu, offset, r)
        return j + difference
    else:
        return bessel_jv(nu, r + offset)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _is_within_taylor_series_range(offset: float, r: float) -> bool:
    """Return whether `_bessel_jv_and_difference_by_taylor_series` applies: ``|offset|`` is at most ``r/4`` and 2."""
    return abs(offset) <= _SERIES_MAX_RELATIVE_OFFSET * r and abs(offset) <= _SERIES_MAX_OFFSET


@numba.njit
def _bessel_jv_of_nonnegative_x(nu: float, x: float) -> float:
    """Return ``J_nu(x)`` for ``x >= 0`` and an order ``nu`` from 0 to 21, from the regime that the module describes.

    The orders up to 21 serve `_bessel_jv_and_jv_of_next_order`, which needs ``J_(nu+1)``.
    """
    if x == 0.0:
        if nu == 0.0:
            return 1.0
        else:
            return 0.0
    elif x * x <= nu + 1.0:
        return _bessel_jv_by_power_series(nu, x)
    elif x < hankel_min_x(nu):
        return _bessel_jv_and_jv_of_next_order_by_miller_recurrence(nu, x)[0]
    else:
        return bessel_by_hankel_expansion(nu, x, is_second_kind=False)


@numba.njit
def _bessel_jv_and_jv_of_next_order(nu: float, x: float) -> tuple[float, float]:
    """Return ``J_nu(x)`` and ``J_(nu+1)(x)`` for ``x > 0``, from 1 run of Miller's recurrence where it applies.

    The regimes are those of `_bessel_jv_of_nonnegative_x`: the power series applies to both orders where it applies
    to ``nu``, and where Hankel's expansion applies, ``J_(nu+1)`` comes from its own regime.
    """
    if x * x <= nu + 1.0:
        return _bessel_jv_by_power_series(nu, x), _bessel_jv_by_power_series(nu + 1.0, x)
    elif x < hankel_min_x(nu):
        return _bessel_jv_and_jv_of_next_order_by_miller_recurrence(nu, x)
    else:
        return bessel_by_hankel_expansion(nu, x, is_second_kind=False), _bessel_jv_of_nonnegative_x(nu + 1.0, x)


@numba.njit
def _bessel_jv_and_difference_by_taylor_series(nu: float, offset: float, r: float) -> tuple[float, float]:
    """Return ``J_nu(r)``, and ``J_nu(r + offset) - J_nu(r)`` as the Taylor series ``sum over k >= 1 of a_k*offset^k``.

    ``a_0 = J_nu(r)`` and ``a_1 = J_nu'(r) = nu/r*J_nu(r) - J_(nu+1)(r)`` (DLMF 10.6.2); Bessel's differential equation
    ``x^2*y'' + x*y' + (x^2 - nu^2)*y = 0`` (DLMF 10.2.1), written for ``x = r + t``, gives the recurrence

        r^2*(k + 2)*(k + 1)*a_(k+2) = -(r*(k + 1)*(2*k + 1)*a_(k+1) + (k^2 + r^2 - nu^2)*a_k + 2*r*a_(k-1) + a_(k-2))

    with ``a_(-1) = a_(-2) = 0``. Next to ``offset = 0`` the sum is about ``a_1*offset``, so its relative error is about
    that of ``a_1``.
    """
    j, j_next = _bessel_jv_and_jv_of_next_order(nu, r)
    r_squared = r * r
    nu_squared = nu * nu
    a_minus_2 = 0.0
    a_minus_1 = 0.0
    a_0 = j
    a_1 = nu / r * j - j_next
    power = offset
    total = a_1 * offset
    n_small_terms = 0
    k = 0
    while n_small_terms < _SERIES_N_SMALL_TERMS:
        # --- a_(k+2) from a_(k-2) to a_(k+1) ----
        a_2 = -(
            r * (k + 1) * (2 * k + 1) * a_1 + (k * k + r_squared - nu_squared) * a_0 + 2.0 * r * a_minus_1 + a_minus_2
        )
        a_2 /= r_squared * (k + 2) * (k + 1)
        power *= offset
        term = a_2 * power
        total += term
        if abs(term) <= _SERIES_TOLERANCE * abs(total):
            n_small_terms += 1
        else:
            n_small_terms = 0
        a_minus_2, a_minus_1, a_0, a_1 = a_minus_1, a_0, a_1, a_2
        k += 1
    return j, total


# ==================================================================================================
#  Helpers: the power series
# ==================================================================================================
@numba.njit
def _bessel_jv_by_power_series(nu: float, x: float) -> float:
    """Return ``J_nu(x)`` from its power series (DLMF 10.2.2), for ``x^2 <= nu + 1``, where its terms shrink.

    The series ``sum over k of (-x^2/4)^k/(k!*(nu + 1)_k)`` is summed in float64, and multiplied by
    ``(x/2)^nu/Gamma(nu + 1)``.
    """
    q = -0.25 * x * x
    term = 1.0
    total = 1.0
    k = 1.0
    while abs(term) > 1e-17 * abs(total):
        term *= q / (k * (nu + k))
        total += term
        k += 1.0
    return total * math.pow(0.5 * x, nu) * reciprocal_gamma_of_sum(nu, 1.0)


# ==================================================================================================
#  Helpers: Miller's backward recurrence
# ==================================================================================================
@numba.njit
def _bessel_jv_and_jv_of_next_order_by_miller_recurrence(nu: float, x: float) -> tuple[float, float]:
    """Return ``J_nu(x)`` and ``J_(nu+1)(x)`` for ``x > 0`` from Miller's backward recurrence in double-double.

    With ``n`` the integer part of ``nu`` and ``v = nu - n``, the recurrence gives values ``f_k`` proportional to
    ``J_(v+k)(x)``, and ``J_(v+k)(x) = (x/2)^v/Gamma(1 + v)*f_k/S``, with ``S`` from
    `miller_recurrence_values`.

    The ratio ``f_k/S`` keeps double-double accuracy through a zero of ``J_nu``, so the relative error next to a zero
    stays close to that of the factor ``(x/2)^v/Gamma(1 + v)``.
    """
    n = math.floor(nu)
    v = nu - n
    f_hi, f_lo, s, factor = miller_recurrence_values(v, x, n)
    return (
        normalize_miller_value(DoubleDouble(f_hi[n], f_lo[n]), s, factor),
        normalize_miller_value(DoubleDouble(f_hi[n + 1], f_lo[n + 1]), s, factor),
    )
