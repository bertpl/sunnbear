"""This module holds the Bessel function of the first kind of real order, ``J_nu(x)``, and 2 functions built on it.

`bessel_jv` takes a real order ``nu`` from 0 to 20, the orders at which its regimes are verified; for a larger order,
Miller's recurrence would run longer. It keeps its relative accuracy, within 6 ulps, also next to the zeros of
``J_nu``, where the value is a sum or a recurrence whose terms cancel, down to a relative distance of 1e-12 from a
zero. Closer to a zero, its absolute error stays below 1e-25, so its sign stays right. It computes ``J_nu(x)`` in 1 of
3 regimes, depending on ``x``:

- **power series,** for ``x^2 <= nu + 1``: the series of DLMF 10.2.2 in float64, whose terms shrink from the first
  one, so nothing cancels;
- **Hankel's expansion,** from ``x >= max(28, nu^2/2)`` on: ``J_nu(x) = sqrt(2/(pi*x))*R*cos(w)``, with the modulus
  ``R`` and the phase ``w = x - (nu/2 + 1/4)*pi + phi`` from the series ``P`` and ``Q`` of DLMF 10.17.3. Next to a
  zero, ``cos(w)`` is the sine of a small reduced phase, which is formed from ``x``, the multiple of ``pi`` and ``phi``
  in double-double arithmetic, so that it keeps its relative accuracy;
- **Miller's backward recurrence,** in between: the recurrence of DLMF 10.6.1 runs down from a high order in
  double-double arithmetic, and the sum of DLMF 10.23.15 normalizes it, so that the value at a zero, the difference of
  2 nearly equal terms of the recurrence, keeps its relative accuracy.

The 2 bounds keep Hankel's expansion where it is accurate:

- ``nu^2/2`` keeps every term of ``P`` and ``Q`` after the first below about 1/2;
- 28 keeps the smallest term of the divergent series ``P`` and ``Q``, about ``exp(-2*x)``, below 1e-24: that term is
  the error of the phase, and so bounds the absolute error of ``J_nu`` next to a zero.

`bessel_jv_difference` computes ``J_nu(r + u) - J_nu(r)`` without cancellation next to ``u = 0``:

- where ``|u|`` is below ``r/4`` and at most 2, it sums the Taylor series of ``J_nu`` about ``r`` from its first term
  ``J_nu'(r)*u`` on, with the coefficients that Bessel's differential equation (DLMF 10.2.1) gives from ``J_nu(r)``
  and ``J_nu'(r)``;
- elsewhere, the 2 values of ``J_nu`` differ by enough that their difference does not cancel.

`bessel_jv_of_sum` computes ``J_nu(r + u)`` with the sum ``r + u`` held without rounding: ``J_nu(r)`` plus the same
Taylor series, where it applies.

The module calls `gamma_function`, not numba's `math.gamma`, whose accuracy differs between platforms. It still calls
functions of the platform's math library, such as `math.pow` and `math.sin`, whose errors differ between platforms,
so the last bits of its results can differ too.

The module `bessel` holds the Bessel functions of orders 0 and 1 from the Cephes Math Library. They take about 17 ns
per value against 0.2 to 6 us for `bessel_jv`, and reach an absolute accuracy of about 1e-15, so they suit a formula
that needs no relative accuracy next to a zero; `bessel_jv` suits one that does, or one of another order.

Sources: Boost.Math's ``bessel_jy.hpp``, for Hankel's expansion; Boost.Math's ``struve.hpp``, for the choice of the
start order of Miller's recurrence and the correction of a rounded order; the formulas of the NIST Digital Library of
Mathematical Functions (DLMF, https://dlmf.nist.gov/10).
"""

# Hankel's expansion in `_hankel_series_rest`, the start order, recurrence and normalization of Miller's recurrence,
# and the correction of a rounded order in `_reciprocal_gamma_of_sum` are ported from C++ code under the Boost Software
# License 1.0, Copyright (c) 2006 Xiaogang Zhang and (C) Copyright Nick Thompson 2026; THIRD_PARTY_NOTICES.md holds
# that code's copyright and license notice.

import math

import numba
import numpy as np

from sunnbear._core.utils.double_double import (
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div,
    dd_div_float,
    dd_mul,
    dd_mul_float,
    dd_sqrt,
    dd_sub,
    two_product,
    two_sum,
)

from .gamma import gamma_function

# `_PI` holds pi to a relative error of about 2^-107; `_SQRT_2_OVER_PI` is sqrt(2/pi).
_PI = DoubleDouble(3.141592653589793, 1.2246467991473532e-16)
_SQRT_2_OVER_PI = 0.7978845608028654
_ONE = DoubleDouble(1.0, 0.0)

# Miller's recurrence starts where its test recurrence exceeds `_MILLER_GROWTH` times its largest value up to the
# order that is needed, plus `_MILLER_EXTRA_ORDERS` orders of margin: the relative error of the recurrence at an order
# is about the ratio of the test recurrence's values there and at the start order, so 1e34 leaves it below
# double-double accuracy. While the recurrence runs, its values are scaled by `_MILLER_RESCALING` whenever 1 exceeds
# `_MILLER_LARGEST_VALUE`.
_MILLER_GROWTH = 1e34
_MILLER_EXTRA_ORDERS = 20
_MILLER_LARGEST_VALUE = 1e200
_MILLER_RESCALING = 2.0**-600

# Hankel's expansion applies from `_HANKEL_MIN_X` on, and from nu^2/2 for a larger order; `_LARGEST_ORDER` is the
# largest order of `bessel_jv`.
_HANKEL_MIN_X = 28.0
_LARGEST_ORDER = 20.0

# `bessel_jv_difference` sums the Taylor series where |u| <= r*`_SERIES_MAX_RELATIVE_OFFSET` and
# |u| <= `_SERIES_MAX_OFFSET`. The series of J_nu about r converges for |u| < r, where the next singularity of a
# solution of Bessel's equation lies at 0; rounding errors in its coefficients grow as (|u|/r)^k, so a quarter of r
# keeps them small.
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
    ``[0, 20]``, and for NaN; it returns 0 at infinity.
    """
    if not 0.0 <= nu <= _LARGEST_ORDER or math.isnan(x) or (x < 0.0 and nu != math.floor(nu)):
        return math.nan
    elif x < 0.0 and 0.5 * nu != math.floor(0.5 * nu):
        return -_bessel_jv_of_nonnegative_x(nu, -x)
    else:
        return _bessel_jv_of_nonnegative_x(nu, abs(x))


@numba.njit
def bessel_jv_difference(nu: float, u: float, r: float) -> float:
    """Return ``J_nu(r + u) - J_nu(r)`` for ``r > 0``, with full precision, also next to ``u = 0``.

    The difference keeps its relative accuracy, about 1e-15, as long as ``J_nu'(r)`` is not close to 0, that is, as
    long as ``r`` does not lie next to an extremum of ``J_nu``:

    - where ``|u|`` is below ``r/4`` and at most 2, the function sums the Taylor series of ``J_nu`` about ``r``,
      without its constant term;
    - elsewhere, it is the difference of the 2 values of ``J_nu``.

    The result is NaN for an order outside ``[0, 20]``, as for `bessel_jv`, and where ``r`` is not a positive finite
    float or ``u`` is NaN.
    """
    if not (0.0 <= nu <= _LARGEST_ORDER and 0.0 < r < math.inf) or math.isnan(u):
        return math.nan
    elif abs(u) <= _SERIES_MAX_RELATIVE_OFFSET * r and abs(u) <= _SERIES_MAX_OFFSET:
        return _bessel_jv_and_difference_by_series(nu, u, r)[1]
    else:
        return bessel_jv(nu, r + u) - bessel_jv(nu, r)


@numba.njit
def bessel_jv_of_sum(nu: float, u: float, r: float) -> float:
    """Return ``J_nu(r + u)`` for ``r > 0``, with the sum ``r + u`` held without rounding.

    Where ``|u|`` is below ``r/4`` and at most 2, the result is ``J_nu(r)`` plus the Taylor series of
    `bessel_jv_difference`; so with ``r`` the float64 nearest to a zero of ``J_nu``, the result keeps its sign, and the
    absolute error of `bessel_jv` next to a zero, also where ``r + u`` lies closer to the zero than the spacing of the
    floats there. Elsewhere, the result is `bessel_jv` at the float64 nearest to ``r + u``.

    The result is NaN for an order outside ``[0, 20]``, as for `bessel_jv`, and where ``r`` is not a positive finite
    float or ``u`` is NaN.
    """
    if not (0.0 <= nu <= _LARGEST_ORDER and 0.0 < r < math.inf) or math.isnan(u):
        return math.nan
    elif abs(u) <= _SERIES_MAX_RELATIVE_OFFSET * r and abs(u) <= _SERIES_MAX_OFFSET:
        j, difference = _bessel_jv_and_difference_by_series(nu, u, r)
        return j + difference
    else:
        return bessel_jv(nu, r + u)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _bessel_jv_of_nonnegative_x(nu: float, x: float) -> float:
    """Return ``J_nu(x)`` for ``x >= 0`` and an order ``nu`` from 0 to 21, from the regime that the module describes.

    The orders up to 21 serve `_bessel_jv_and_next_order`, which needs ``J_(nu+1)``.
    """
    if x == 0.0:
        if nu == 0.0:
            return 1.0
        else:
            return 0.0
    elif x == math.inf:
        return 0.0
    elif x * x <= nu + 1.0:
        return _bessel_jv_by_power_series(nu, x)
    elif x < _hankel_min_x(nu):
        return _bessel_jv_and_next_order_by_miller_recurrence(nu, x)[0]
    else:
        return _bessel_jv_by_hankel_expansion(nu, x)


@numba.njit
def _bessel_jv_and_next_order(nu: float, x: float) -> tuple[float, float]:
    """Return ``J_nu(x)`` and ``J_(nu+1)(x)`` for ``x > 0``, from 1 run of Miller's recurrence where it applies.

    The regimes are those of `_bessel_jv_of_nonnegative_x`: the power series applies to both orders where it applies
    to ``nu``, and in Hankel's range, ``J_(nu+1)`` comes from its own regime.
    """
    if x * x <= nu + 1.0:
        return _bessel_jv_by_power_series(nu, x), _bessel_jv_by_power_series(nu + 1.0, x)
    elif x < _hankel_min_x(nu):
        return _bessel_jv_and_next_order_by_miller_recurrence(nu, x)
    else:
        return _bessel_jv_by_hankel_expansion(nu, x), _bessel_jv_of_nonnegative_x(nu + 1.0, x)


@numba.njit
def _bessel_jv_and_difference_by_series(nu: float, u: float, r: float) -> tuple[float, float]:
    """Return ``J_nu(r)``, and ``J_nu(r + u) - J_nu(r)`` as the Taylor series ``sum over k >= 1 of a_k*u^k``.

    ``a_0 = J_nu(r)`` and ``a_1 = J_nu'(r) = nu/r*J_nu(r) - J_(nu+1)(r)`` (DLMF 10.6.2); Bessel's differential equation
    ``x^2*y'' + x*y' + (x^2 - nu^2)*y = 0`` (DLMF 10.2.1), written for ``x = r + t``, gives the recurrence

        r^2*(k + 2)*(k + 1)*a_(k+2) = -(r*(k + 1)*(2*k + 1)*a_(k+1) + (k^2 + r^2 - nu^2)*a_k + 2*r*a_(k-1) + a_(k-2))

    with ``a_(-1) = a_(-2) = 0``. Next to ``u = 0`` the sum is about ``a_1*u``, so its relative error is about that of
    ``a_1``.
    """
    j, j_next = _bessel_jv_and_next_order(nu, r)
    r_squared = r * r
    nu_squared = nu * nu
    a_minus_2 = 0.0
    a_minus_1 = 0.0
    a_0 = j
    a_1 = nu / r * j - j_next
    power = u
    total = a_1 * u
    n_small_terms = 0
    k = 0
    while n_small_terms < _SERIES_N_SMALL_TERMS:
        # --- a_(k+2) from a_(k-2) to a_(k+1) ---
        a_2 = -(
            r * (k + 1) * (2 * k + 1) * a_1 + (k * k + r_squared - nu_squared) * a_0 + 2.0 * r * a_minus_1 + a_minus_2
        )
        a_2 /= r_squared * (k + 2) * (k + 1)
        power *= u
        term = a_2 * power
        total += term
        if abs(term) <= _SERIES_TOLERANCE * abs(total):
            n_small_terms += 1
        else:
            n_small_terms = 0
        a_minus_2, a_minus_1, a_0, a_1 = a_minus_1, a_0, a_1, a_2
        k += 1
    return j, total


@numba.njit
def _reciprocal_gamma_of_sum(nu: float, c: float) -> float:
    """Return ``1/Gamma(nu + c)`` for ``nu + c > 0``, with the rounding error of ``nu + c`` corrected to first order.

    With ``b`` the float64 nearest to ``nu + c`` and ``db = nu + c - b``, the result is
    ``(1 - db*psi(b))/Gamma(b)``, from the derivative ``-psi/Gamma`` of ``1/Gamma``, as Boost.Math's ``struve.hpp``
    corrects a rounded order in its function ``scale``.
    """
    order = two_sum(nu, c)
    return (1.0 - order.lo * _digamma_approximation(order.hi)) / gamma_function(order.hi)


@numba.njit
def _digamma_approximation(b: float) -> float:
    """Return ``psi(b)`` for ``b > 0``, to a relative error of about 1e-9.

    The recurrence ``psi(b) = psi(b + 1) - 1/b`` moves ``b`` to 8 or above, where the asymptotic series of DLMF 5.11.2
    applies; a first-order correction, as in `_reciprocal_gamma_of_sum`, needs only a few digits.
    """
    shift = 0.0
    while b < 8.0:
        shift -= 1.0 / b
        b += 1.0
    w = 1.0 / (b * b)
    return shift + math.log(b) - 0.5 / b - w * (1.0 / 12.0 - w * (1.0 / 120.0 - w / 252.0))


# --------------------------------------------------------------------------------------------------
#  The power series
# --------------------------------------------------------------------------------------------------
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
    return total * math.pow(0.5 * x, nu) * _reciprocal_gamma_of_sum(nu, 1.0)


# --------------------------------------------------------------------------------------------------
#  Miller's backward recurrence
# --------------------------------------------------------------------------------------------------
@numba.njit
def _bessel_jv_and_next_order_by_miller_recurrence(nu: float, x: float) -> tuple[float, float]:
    """Return ``J_nu(x)`` and ``J_(nu+1)(x)`` for ``x > 0`` from Miller's backward recurrence in double-double.

    With ``n`` the integer part of ``nu`` and ``v = nu - n``, the recurrence gives values ``f_k`` proportional to
    ``J_(v+k)(x)``, and ``J_(v+k)(x) = (x/2)^v/Gamma(1 + v)*f_k/S``, with the sum ``S`` of
    `_miller_normalization`. The ratio ``f_k/S`` keeps double-double accuracy through a zero of ``J_nu``, so the
    relative error next to a zero stays close to that of the factor ``(x/2)^v/Gamma(1 + v)``.
    """
    n = math.floor(nu)
    v = nu - n
    n_start = _miller_start_order(v, x, n)
    f_hi, f_lo = _miller_backward_recurrence(v, x, n_start)
    s = _miller_normalization(v, f_hi, f_lo, n_start)
    factor = math.pow(0.5 * x, v) * _reciprocal_gamma_of_sum(v, 1.0)
    ratio = dd_div(DoubleDouble(f_hi[n], f_lo[n]), s)
    ratio_next = dd_div(DoubleDouble(f_hi[n + 1], f_lo[n + 1]), s)
    return factor * ratio.hi + factor * ratio.lo, factor * ratio_next.hi + factor * ratio_next.lo


@numba.njit
def _miller_start_order(v: float, x: float, n_needed: int) -> int:
    """Return the order ``k`` at which Miller's recurrence for the orders ``v + k`` starts.

    The test recurrence ``p_(k+1) = 2*(v + k)/x*p_k - p_(k-1)`` grows as ``Y_(v+k)/J_(v+k)``, and Miller's relative
    error at an order ``k`` is about ``|p_k/p_start|``. The loop runs until ``|p|`` exceeds `_MILLER_GROWTH` times the
    largest ``|p|`` up to the order ``n_needed + 1``, then adds `_MILLER_EXTRA_ORDERS` orders. This is the forward
    test of Boost.Math's ``struve.hpp``, in its function ``neumann_series``, with a double-double target in place of
    float64's machine epsilon.
    """
    p_previous = 0.0
    p = 1.0
    p_largest = 1.0
    k = 0
    while k <= n_needed + 1 or abs(p) <= _MILLER_GROWTH * p_largest:
        p_previous, p = p, 2.0 * (v + k + 1.0) / x * p - p_previous
        k += 1
        if k <= n_needed + 1:
            p_largest = max(p_largest, abs(p))
    return k + _MILLER_EXTRA_ORDERS


@numba.njit
def _miller_backward_recurrence(v: float, x: float, n_start: int) -> tuple[np.ndarray, np.ndarray]:
    """Return the ``hi`` and ``lo`` parts of values ``f_k`` proportional to ``J_(v+k)(x)``, for ``k`` up to ``n_start``.

    The recurrence ``f_(k-1) = 2*(v + k)/x*f_k - f_(k+1)`` (DLMF 10.6.1) runs from ``f_(n_start+1) = 0`` and
    ``f_(n_start) = 1`` down to ``f_0``, in double-double. Whenever a value exceeds `_MILLER_LARGEST_VALUE`, every value
    computed so far is scaled by `_MILLER_RESCALING`.
    """
    f_hi = np.zeros(n_start + 2)
    f_lo = np.zeros(n_start + 2)
    f_hi[n_start] = 1.0
    two_over_x = dd_div_float(DoubleDouble(2.0, 0.0), x)
    for k in range(n_start, 0, -1):
        coefficient = dd_mul(two_sum(v, float(k)), two_over_x)
        f = dd_sub(dd_mul(coefficient, DoubleDouble(f_hi[k], f_lo[k])), DoubleDouble(f_hi[k + 1], f_lo[k + 1]))
        f_hi[k - 1] = f.hi
        f_lo[k - 1] = f.lo
        if abs(f.hi) > _MILLER_LARGEST_VALUE:
            for i in range(k - 1, n_start + 2):
                f_hi[i] *= _MILLER_RESCALING
                f_lo[i] *= _MILLER_RESCALING
    return f_hi, f_lo


@numba.njit
def _miller_normalization(v: float, f_hi: np.ndarray, f_lo: np.ndarray, n_start: int) -> DoubleDouble:
    """Return the double-double ``S`` with ``J_(v+k)(x) = (x/2)^v/Gamma(1 + v)*f_k/S``.

    ``S = f_0 + sum over j >= 1 of (v + 2*j)*(v + 1)_(j-1)/j!*f_(2*j)``, from DLMF 10.23.15,
    ``(x/2)^v = sum over j of (v + 2*j)*Gamma(v + j)/j!*J_(v+2*j)(x)``, divided by ``Gamma(1 + v)``.
    """
    s = DoubleDouble(f_hi[0], f_lo[0])
    pochhammer_over_factorial = _ONE
    j = 1
    while 2 * j <= n_start + 1:
        weight = dd_mul(two_sum(v, 2.0 * j), pochhammer_over_factorial)
        s = dd_add(s, dd_mul(weight, DoubleDouble(f_hi[2 * j], f_lo[2 * j])))
        pochhammer_over_factorial = dd_div_float(dd_mul(pochhammer_over_factorial, two_sum(v, float(j))), j + 1.0)
        j += 1
    return s


# --------------------------------------------------------------------------------------------------
#  Hankel's expansion
# --------------------------------------------------------------------------------------------------
@numba.njit
def _hankel_min_x(nu: float) -> float:
    """Return the ``x`` from which Hankel's expansion of order ``nu`` applies: ``max(28, nu^2/2)``."""
    return max(_HANKEL_MIN_X, 0.5 * nu * nu)


@numba.njit
def _bessel_jv_by_hankel_expansion(nu: float, x: float) -> float:
    """Return ``J_nu(x)`` from Hankel's expansion in modulus-phase form, for ``x >= max(28, nu^2/2)``.

    ``J_nu(x) = sqrt(2/(pi*x))*R*cos(w)``, with ``P = R*cos(phi)``, ``Q = R*sin(phi)`` and
    ``w = x - (nu/2 + 1/4)*pi + phi`` (DLMF 10.17.3 and 10.18.4). Next to a zero, the result is ``R`` times the sine
    of a small reduced phase ``w - (2*k + 1)*pi/2``, so its relative error is that of the reduced phase:

    - the reduced phase is formed in double-double from ``x``, the multiple of ``pi`` and the leading term
      ``q1 = (4*nu^2 - 1)/(8*x)`` of ``phi``;
    - the rest of ``phi`` is ``(atan(t) - t) + (Q - q1*P)/P``, with ``t = Q/P``, whose parts do not cancel. It is
      computed in float64, and again in double-double where its rounding error would exceed a quarter of the reduced
      phase.
    """
    p_rest, q_rest = _hankel_series_rest(nu, x)
    # --- the leading term q1 of the phase -------
    q1 = dd_div_float(dd_add_float(dd_mul_float(two_product(nu, nu), 4.0), -1.0), 8.0 * x)
    p = 1.0 + p_rest
    q = q1.hi + q_rest
    atan_part = _atan_minus_argument(q / p)
    phase_rest = DoubleDouble(atan_part + (q_rest - q1.hi * p_rest) / p, 0.0)
    # `phase_rest_size` bounds the parts of the rest of phi whose rounding errors enter the reduced phase
    phase_rest_size = abs(atan_part) + abs(q_rest) + abs(q1.hi * p_rest)
    modulus = _SQRT_2_OVER_PI / math.sqrt(x) * math.hypot(p, q)
    # --- the reduced phase w - k*pi/2, in double-double ---
    w_approximation = x - (0.5 * nu + 0.25) * _PI.hi + q1.hi + phase_rest.hi
    k = math.floor(w_approximation / (0.5 * _PI.hi) + 0.5)
    multiple_of_pi = dd_add(dd_mul_float(_PI, 0.5 * nu), dd_mul_float(_PI, (2.0 * k + 1.0) * 0.25))
    x_minus_multiple = dd_add(dd_sub(DoubleDouble(x, 0.0), multiple_of_pi), q1)
    reduced_phase = dd_add(x_minus_multiple, phase_rest)
    if phase_rest_size > 0.25 * abs(reduced_phase.hi):
        # next to a zero, the float64 rounding of the rest of phi would dominate the error of the reduced phase
        phase_rest = _hankel_phase_rest_in_double_double(nu, x, q1)
        reduced_phase = dd_add(x_minus_multiple, phase_rest)
    sine = math.sin(reduced_phase.hi)
    cosine = math.cos(reduced_phase.hi)
    sine_of_reduced_phase = sine + reduced_phase.lo * cosine
    cosine_of_reduced_phase = cosine - reduced_phase.lo * sine
    # --- cos(w), from w = reduced phase + k*pi/2 ---
    quarter_turns = int(k - 4.0 * math.floor(k / 4.0))
    if quarter_turns == 0:
        cosine_of_w = cosine_of_reduced_phase
    elif quarter_turns == 1:
        cosine_of_w = -sine_of_reduced_phase
    elif quarter_turns == 2:
        cosine_of_w = -cosine_of_reduced_phase
    else:
        cosine_of_w = sine_of_reduced_phase
    return modulus * cosine_of_w


@numba.njit
def _hankel_series_rest(nu: float, x: float) -> tuple[float, float]:
    """Return ``P - 1`` and ``Q - q1`` of Hankel's expansion (DLMF 10.17.3), for ``x >= max(28, nu^2/2)``.

    ``q1 = (4*nu^2 - 1)/(8*x)`` is the first term of ``Q``, which the caller carries in double-double. The series
    diverge; the loop sums them down to a term below 1e-32, or stops at their smallest term, because the error of the
    sum is an error of the phase; for ``x >= 28``, that smallest term is below 1e-24. This is Boost.Math's function
    ``hankel_PQ`` of ``bessel_jy.hpp``, with the first term of ``Q`` left out.
    """
    mu = 4.0 * nu * nu
    eight_x = 8.0 * x
    term = (mu - 1.0) / eight_x
    p_rest = 0.0
    q_rest = 0.0
    k = 2.0
    odd = 3.0
    i = 0
    while True:
        multiplier = (odd * odd - mu) / (k * eight_x)
        if i % 2 == 1:
            multiplier = -multiplier
        if odd * odd > mu and abs(multiplier) >= 1.0:
            return p_rest, q_rest
        term *= multiplier
        if i % 2 == 0:
            p_rest += term
        else:
            q_rest += term
        if abs(term) < 1e-32:
            return p_rest, q_rest
        k += 1.0
        odd += 2.0
        i += 1


@numba.njit
def _hankel_phase_rest_in_double_double(nu: float, x: float, q1: DoubleDouble) -> DoubleDouble:
    """Return ``phi - q1`` in double-double, with ``phi = atan(Q/P)`` and ``q1 = (4*nu^2 - 1)/(8*x)``.

    The function sums ``P - 1`` and ``Q - q1`` in double-double, with the recurrence of `_hankel_series_rest`, and
    returns ``(Q_rest - q1*P_rest)/P + (atan(t) - t)``, with ``t = Q/P``.
    """
    nu_squared = two_product(nu, nu)
    mu = DoubleDouble(4.0 * nu_squared.hi, 4.0 * nu_squared.lo)
    eight_x = 8.0 * x
    term = q1
    p_rest = DoubleDouble(0.0, 0.0)
    q_rest = DoubleDouble(0.0, 0.0)
    k = 2.0
    odd = 3.0
    i = 0
    is_summed = False
    while not is_summed:
        numerator = dd_sub(DoubleDouble(odd * odd, 0.0), mu)
        if i % 2 == 1:
            numerator = DoubleDouble(-numerator.hi, -numerator.lo)
        multiplier = dd_div(numerator, two_product(k, eight_x))
        if odd * odd > mu.hi and abs(multiplier.hi) >= 1.0:
            is_summed = True
        else:
            term = dd_mul(term, multiplier)
            if i % 2 == 0:
                p_rest = dd_add(p_rest, term)
            else:
                q_rest = dd_add(q_rest, term)
            is_summed = abs(term.hi) < 1e-34
            k += 1.0
            odd += 2.0
            i += 1
    p = dd_add_float(p_rest, 1.0)
    q = dd_add(q1, q_rest)
    ratio_part = dd_div(dd_sub(q_rest, dd_mul(q1, p_rest)), p)
    return dd_add(ratio_part, _atan_minus_argument_in_double_double(dd_div(q, p)))


@numba.njit
def _atan_minus_argument(t: float) -> float:
    """Return ``atan(t) - t``, without cancellation for ``|t| < 1/2``, from its Taylor series (DLMF 4.24.3)."""
    if abs(t) >= 0.5:
        return math.atan(t) - t
    else:
        t_squared = t * t
        power = t * t_squared
        total = 0.0
        k = 3.0
        sign = -1.0
        while True:
            term = sign * power / k
            total += term
            if abs(term) <= 1e-18 * abs(total):
                return total
            power *= t_squared
            k += 2.0
            sign = -sign


@numba.njit
def _atan_minus_argument_in_double_double(t: DoubleDouble) -> DoubleDouble:
    """Return ``atan(t) - t`` in double-double, for ``|t| <= 2``.

    The function halves the argument with ``atan(t) - t = 2*(atan(t') - t') - t^3/d^2``, with ``t' = t/d`` and
    ``d = 1 + sqrt(1 + t^2)``, until ``|t| <= 1/4``, then sums the Taylor series (DLMF 4.24.3). The parts of each step
    have 1 sign, so nothing cancels.
    """
    total = DoubleDouble(0.0, 0.0)
    scale = 1.0
    while abs(t.hi) > 0.25:
        t_squared = dd_mul(t, t)
        d = dd_add_float(dd_sqrt(dd_add_float(t_squared, 1.0)), 1.0)
        cube_over_d_squared = dd_div(dd_div(dd_mul(t_squared, t), d), d)
        total = dd_sub(total, dd_mul_float(cube_over_d_squared, scale))
        t = dd_div(t, d)
        scale *= 2.0
    t_squared = dd_mul(t, t)
    power = dd_mul(t, t_squared)
    series = DoubleDouble(0.0, 0.0)
    k = 3.0
    sign = -1.0
    while abs(power.hi) > 1e-34 * max(abs(series.hi), 1e-300):
        series = dd_add(series, dd_mul_float(dd_div_float(power, k), sign))
        power = dd_mul(power, t_squared)
        k += 2.0
        sign = -sign
    return dd_add(total, dd_mul_float(series, scale))
