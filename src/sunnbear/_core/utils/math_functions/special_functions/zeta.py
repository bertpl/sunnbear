"""This module holds the Riemann zeta function on the real line, and the difference of 2 of its values.

`riemann_zeta` is within 8 ulps on the real line, also next to its pole at 1 and next to its trivial zeros at -2, -4,
-6, ... It computes ``zeta(x)`` in 1 of these ways, depending on the range of ``x``:

- **below -1e-8:** the reflection formula
  ``zeta(x) = 2*(2*pi)^(x - 1)*sin(pi*x/2)*Gamma(1 - x)*zeta(1 - x)`` (DLMF 25.4.2), with ``sin(pi*x/2)`` from
  `dd_sin_pi`, so that the reflection formula keeps its relative accuracy next to each trivial zero;
- **from -1e-8 to 1e-8:** the Taylor polynomial ``-1/2 - ln(2*pi)*x/2`` (DLMF 25.6.1 and 25.6.11);
- **up to 2:** Boost.Math's rational approximations of ``zeta``, each with the pole term ``1/(x - 1)`` added separately;
- **above 2 and up to 10:** ``1 + (zeta(x) - 1)``, with ``zeta(x) - 1 = 2^-x + 3^-x + ...`` from its Euler-Maclaurin
  sum (DLMF 2.10.1), as the Cephes Math Library computes the Hurwitz zeta function ``zeta(x, 2)``;
- **above 10:** ``1 + (zeta(x) - 1)``, with ``zeta(x) - 1`` from the Cephes Math Library's rational approximation up
  to 50, and from the sum of the terms ``n^-x`` above 50.

`riemann_zeta_difference` computes ``zeta(r + u) - zeta(r)`` without cancellation next to ``u = 0``:

- **above -2,** with ``s = r + u``, the value at ``r`` of each term of the Euler-Maclaurin sum
  ``1 + 2^-s + ... + 10^-s`` and of its remainder is subtracted from its value at ``s`` in a form whose value is
  proportional to ``u``, such as ``n^-(r + u) - n^-r = n^-r*expm1(-u*ln(n))``; so the difference keeps its relative
  accuracy, also on the near-flat approach of ``zeta`` to 1 for a large ``x``;
- **from -2 down,** where the terms of the sum would cancel, `riemann_zeta_difference` subtracts the 2 values of
  `riemann_zeta`, with ``sin(pi*(r + u)/2)`` computed from ``r + u`` held without rounding as a double-double; at a
  trivial zero ``r``, ``zeta(r)`` is 0, so the difference keeps the relative accuracy of `riemann_zeta`.

The module calls `gamma_function`, not numba's `math.gamma`, whose accuracy differs between platforms. It still calls
other functions of the platform's math library, such as `math.exp` and `math.pow`, whose errors differ between
platforms, so the last bits of its results can differ too.

Sources: Boost.Math's ``zeta.hpp``, its rational approximations for 53 bits; the Cephes Math Library, through SciPy's
xsf, its ``zetac.h`` and ``zeta.h``; the formulas of the NIST Digital Library of Mathematical Functions (DLMF,
https://dlmf.nist.gov/25), and the double-double arithmetic of `sunnbear._core.utils.double_double`.
"""

# The rational approximations of `_zeta_by_boost_approximations` are ported from C++ code under the Boost Software
# License 1.0, (C) Copyright John Maddock 2007, 2014, and the reflection formula's arrangement in `_zeta_by_reflection`
# follows that code. `_zeta_minus_one_by_cephes_approximation_and_sums` and `_zeta_minus_one_by_euler_maclaurin` are
# ported from C++ code under the BSD 3-Clause license, (c) 2024 SciPy, itself translated from the Cephes Math Library,
# (c) Stephen L. Moshier. THIRD_PARTY_NOTICES.md holds the copyright and license notices of both.

import math

import numba

from sunnbear._core.utils.double_double import DoubleDouble, dd_sin_pi, two_sum

from .bernoulli_numbers import BERNOULLI_NUMBERS_B2_B4_TO_B30
from .gamma import gamma_function
from .polynomials import evaluate_monic_polynomial, evaluate_polynomial, evaluate_polynomial_in_ascending_powers

_UNIT_ROUNDOFF = 2.0**-53
_LN_TWO_PI = 1.8378770664093456
_HALF_LN_TWO_PI = 0.5 * _LN_TWO_PI
# float64(2*pi) = 2*pi*(1 + `_TWO_PI_RELATIVE_ERROR`), so that math.pow(math.tau, -y) carries a relative error of about
# -y*_TWO_PI_RELATIVE_ERROR, which the reflection formula removes; mpmath computed it at 50 digits.
_TWO_PI_RELATIVE_ERROR = -3.8981718325193755e-17
_SQRT_PI = 1.772453850905516

# Below `_EULER_MACLAURIN_MIN_S`, the terms of the Euler-Maclaurin sum would cancel, so `riemann_zeta_difference` uses
# that sum only above it.
_EULER_MACLAURIN_MIN_S = -2.0
# The Euler-Maclaurin sum adds the terms n^-s for n up to `_EULER_MACLAURIN_N - 1`, and expands the rest at
# w = `_EULER_MACLAURIN_N`: w^(1 - s)/(s - 1) + w^-s/2 + sum over j of B_2j/(2j)!*(s)_(2j - 1)*w^(-s - 2j + 1), with
# (s)_m = s*(s + 1)*...*(s + m - 1). Its 12 terms, j from 1 to 12, leave a remainder below 1e-20 of zeta(s) - 1 for s
# from -2 on.
_EULER_MACLAURIN_N = 11
_BERNOULLI_TERM_FACTORS = tuple(
    float(b / math.factorial(2 * k)) for k, b in enumerate(BERNOULLI_NUMBERS_B2_B4_TO_B30[:12], start=1)
)

# fmt: off
# The tuples below hold the coefficients of Boost.Math's rational approximations of zeta for 53 bits, from the
# constant term up, as Boost lists them.
_ZETA_BELOW_1_P = (
    0.24339294433593750202, -0.49092470516353571651, 0.0557616214776046784287, -0.00320912498879085894856,
    0.000451534528645796438704, -0.933241270357061460782e-5,
)
_ZETA_BELOW_1_Q = (
    1.0, -0.279960334310344432495, 0.0419676223309986037706, -0.00413421406552171059003,
    0.00024978985622317935355, -0.101855788418564031874e-4,
)
_ZETA_1_TO_2_P = (
    0.577215664901532860516, 0.243210646940107164097, 0.0417364673988216497593, 0.00390252087072843288378,
    0.000249606367151877175456, 0.110108440976732897969e-4,
)
_ZETA_1_TO_2_Q = (
    1.0, 0.295201277126631761737, 0.043460910607305495864, 0.00434930582085826330659,
    0.000255784226140488490982, 0.10991819782396112081e-4,
)
_ZETA_2_TO_4_Y = 0.6986598968505859375
_ZETA_2_TO_4_P = (
    -0.0537258300023595030676, 0.0445163473292365591906, 0.0128677673534519952905, 0.00097541770457391752726,
    0.769875101573654070925e-4, 0.328032510000383084155e-5,
)
_ZETA_2_TO_4_Q = (
    1.0, 0.33383194553034051422, 0.0487798431291407621462, 0.00479039708573558490716,
    0.000270776703956336357707, 0.106951867532057341359e-4, 0.236276623974978646399e-7,
)
_ZETA_4_TO_7_P = (
    -2.49710190602259410021, -2.60013301809475665334, -0.939260435377109939261, -0.138448617995741530935,
    -0.00701721240549802377623, -0.229257310594893932383e-4,
)
_ZETA_4_TO_7_Q = (
    1.0, 0.706039025937745133628, 0.15739599649558626358, 0.0106117950976845084417, -0.36910273311764618902e-4,
    0.493409563927590008943e-5, -0.234055487025287216506e-6, 0.718833729365459760664e-8,
    -0.1129200113474947419e-9,
)
_ZETA_7_TO_15_P = (
    -4.78558028495135619286, -1.89197364881972536382, -0.211407134874412820099, -0.000189204758260076688518,
    0.00115140923889178742086, 0.639949204213164496988e-4, 0.139348932445324888343e-5,
)
_ZETA_7_TO_15_Q = (
    1.0, 0.244345337378188557777, 0.00873370754492288653669, -0.00117592765334434471562,
    -0.743743682899933180415e-4, -0.21750464515767984778e-5, 0.471001264003076486547e-8,
    -0.833378440625385520576e-10, 0.699841545204845636531e-12,
)
_ZETA_15_TO_36_P = (
    -10.3948950573308896825, -2.85827219671106697179, -0.347728266539245787271, -0.0251156064655346341766,
    -0.00119459173416968685689, -0.382529323507967522614e-4, -0.785523633796723466968e-6,
    -0.821465709095465524192e-8,
)
_ZETA_15_TO_36_Q = (
    1.0, 0.208196333572671890965, 0.0195687657317205033485, 0.00111079638102485921877,
    0.408507746266039256231e-4, 0.955561123065693483991e-6, 0.118507153474022900583e-7,
    0.222609483627352615142e-14,
)

# The tuples below hold the coefficients of the Cephes Math Library's rational approximation of
# ln(zeta(x) - 1 - 2^-x) on (10, 50], from the highest power down; `_ZETA_MINUS_ONE_10_TO_50_Q` is monic, without its
# leading 1.
_ZETA_MINUS_ONE_10_TO_50_P = (
    8.70728567484590192539e6, 1.76506865670346462757e8, 2.60889506707483264896e10, 5.29806374009894791647e11,
    2.26888156119238241487e13, 3.31884402932705083599e14, 5.13778997975868230192e15, -1.98123688133907171455e15,
    -9.92763810039983572356e16, 7.82905376180870586444e16, 9.26786275768927717187e16,
)
_ZETA_MINUS_ONE_10_TO_50_Q = (
    -7.92625410563741062861e6, -1.60529969932920229676e8, -2.37669260975543221788e10, -4.80319584350455169857e11,
    -2.07820961754173320170e13, -2.96075404507272223680e14, -4.86299103694609136686e15, 5.34589509675789930199e15,
    5.71464111092297631292e16, -1.79915597658676556828e16,
)
# fmt: on


@numba.njit
def riemann_zeta(x: float) -> float:
    """Return the Riemann zeta function ``zeta(x)``, within 8 ulps: infinity at the pole 1, NaN for NaN.

    The result is exactly 0 at the trivial zeros -2, -4, -6, ..., and infinite below about -260, where ``zeta(x)``
    overflows float64.
    """
    return _riemann_zeta_of_double_double(DoubleDouble(x, 0.0))


@numba.njit
def riemann_zeta_difference(u: float, r: float) -> float:
    """Return ``zeta(r + u) - zeta(r)`` with full precision, also next to ``u = 0``.

    Where ``r`` and ``r + u`` lie above -2, the difference keeps its relative accuracy:

    - about 1e-15 for ``r`` from 0 on, also where ``zeta(r + u)`` and ``zeta(r)`` are close to 1;
    - worsening to about 1e-11 next to -2, where the terms of the Euler-Maclaurin sum cancel.

    Elsewhere, it is the difference of 2 values of ``zeta`` that each keep their relative accuracy; at a trivial zero
    ``r``, where ``zeta(r)`` is 0, the difference keeps its relative accuracy too.

    The result is infinite where ``r`` or ``r + u`` is the pole 1, and NaN where ``r`` or ``u`` is NaN.
    """
    if r > _EULER_MACLAURIN_MIN_S and r + u > _EULER_MACLAURIN_MIN_S:
        return _zeta_difference_by_euler_maclaurin(u, r)
    else:
        return _riemann_zeta_of_double_double(two_sum(r, u)) - riemann_zeta(r)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _riemann_zeta_of_double_double(x: DoubleDouble) -> float:
    """Return ``zeta(x)`` for the double-double `x`, in the ranges of `riemann_zeta`.

    The ranges use ``x.hi``, because ``x.lo`` changes their results by less than the results' own rounding error. The
    exception is the reflection formula, below -1e-8, which uses ``x.lo`` in ``sin(pi*x/2)``, the factor that is 0 at
    each trivial zero, and in the rounding error of ``1 - x``.
    """
    if math.isnan(x.hi):
        return x.hi
    elif x.hi == 1.0:
        return math.inf
    elif abs(x.hi) < 1e-8:
        return -0.5 - _HALF_LN_TWO_PI * x.hi
    elif x.hi < 0.0:
        return _zeta_by_reflection(x)
    elif x.hi <= 2.0:
        return _zeta_by_boost_approximations(x.hi, 1.0 - x.hi)
    elif x.hi <= 10.0:
        return 1.0 + _zeta_minus_one_by_euler_maclaurin(x.hi)
    else:
        return 1.0 + _zeta_minus_one_by_cephes_approximation_and_sums(x.hi)


@numba.njit
def _zeta_by_boost_approximations(s: float, one_minus_s: float) -> float:
    """Return ``zeta(s)`` for ``s >= 0``, from Boost.Math's rational approximations for 53 bits.

    `one_minus_s` is the exact ``1 - s``; the caller passes it separately because in the reflection formula ``s`` is
    rounded while ``1 - s`` is exact. Up to ``s = 4``, the pole term ``1/(s - 1)`` is computed as ``-1/one_minus_s``.
    """
    if s < 1.0:
        result = evaluate_polynomial_in_ascending_powers(
            one_minus_s, _ZETA_BELOW_1_P
        ) / evaluate_polynomial_in_ascending_powers(one_minus_s, _ZETA_BELOW_1_Q)
        result -= 1.2433929443359375
        result += one_minus_s
        return result / one_minus_s
    elif s <= 2.0:
        rational = evaluate_polynomial_in_ascending_powers(
            -one_minus_s, _ZETA_1_TO_2_P
        ) / evaluate_polynomial_in_ascending_powers(-one_minus_s, _ZETA_1_TO_2_Q)
        return rational - 1.0 / one_minus_s
    elif s <= 4.0:
        s_minus_2 = -1.0 - one_minus_s
        rational = evaluate_polynomial_in_ascending_powers(
            s_minus_2, _ZETA_2_TO_4_P
        ) / evaluate_polynomial_in_ascending_powers(s_minus_2, _ZETA_2_TO_4_Q)
        return rational + _ZETA_2_TO_4_Y - 1.0 / one_minus_s
    elif s <= 7.0:
        t = s - 4.0
        return 1.0 + math.exp(
            evaluate_polynomial_in_ascending_powers(t, _ZETA_4_TO_7_P)
            / evaluate_polynomial_in_ascending_powers(t, _ZETA_4_TO_7_Q)
        )
    elif s < 15.0:
        t = s - 7.0
        return 1.0 + math.exp(
            evaluate_polynomial_in_ascending_powers(t, _ZETA_7_TO_15_P)
            / evaluate_polynomial_in_ascending_powers(t, _ZETA_7_TO_15_Q)
        )
    elif s < 36.0:
        t = s - 15.0
        return 1.0 + math.exp(
            evaluate_polynomial_in_ascending_powers(t, _ZETA_15_TO_36_P)
            / evaluate_polynomial_in_ascending_powers(t, _ZETA_15_TO_36_Q)
        )
    else:
        return 1.0 + math.pow(2.0, -s)


@numba.njit
def _zeta_minus_one_by_euler_maclaurin(s: float) -> float:
    """Return ``zeta(s) - 1`` for ``s > 1``, from its Euler-Maclaurin sum, within 1 ulp on ``(2, 10]``.

    The expansion at ``w = 11`` comes first; then the terms ``n^-s``, for ``n`` from 10 down to 2, are added with
    Neumaier's compensated summation, so that the rounding of the additions costs at most about 1 ulp.
    """
    w = float(_EULER_MACLAURIN_N)
    w_power = math.pow(w, -s)
    # --- the Bernoulli terms --------------------
    bernoulli_sum = 0.0
    rising_factorial = s
    power = w_power / w
    for j, factor in enumerate(_BERNOULLI_TERM_FACTORS):
        term = factor * rising_factorial * power
        bernoulli_sum += term
        if abs(term) < _UNIT_ROUNDOFF * 1e-3 * w_power:
            break
        rising_factorial *= (s + 2.0 * j + 1.0) * (s + 2.0 * j + 2.0)
        power /= w * w
    # --- the terms n^-s, compensated ------------
    total = two_sum(bernoulli_sum + 0.5 * w_power, w * w_power / (s - 1.0))
    compensation = total.lo
    for n in range(_EULER_MACLAURIN_N - 1, 1, -1):
        total = two_sum(total.hi, math.pow(float(n), -s))
        compensation += total.lo
    return total.hi + compensation


@numba.njit
def _zeta_minus_one_by_cephes_approximation_and_sums(s: float) -> float:
    """Return ``zeta(s) - 1`` for ``s > 10``, with its relative accuracy, as the Cephes Math Library computes it.

    The method depends on ``s``:

    - up to 50: ``2^-s`` plus the exponential of a rational approximation;
    - up to 127: the sum of the odd terms ``3^-s + 5^-s + ...`` until a term falls below 2^-53 of the sum, combined
      with ``2^-s``;
    - from 127 on: ``2^-s``, beside which the other terms are below 2^-53.
    """
    if s >= 127.0:
        return math.pow(2.0, -s)
    elif s <= 50.0:
        rational = evaluate_polynomial(s, _ZETA_MINUS_ONE_10_TO_50_P) / evaluate_monic_polynomial(
            s, _ZETA_MINUS_ONE_10_TO_50_Q
        )
        return math.exp(rational) + math.pow(2.0, -s)
    else:
        # `odd_sum` is the sum over odd n of n^-s, and zeta(s) - 1 = (odd_sum + 2^-s)/(1 - 2^-s), because the even
        # terms are 2^-s times zeta(s)
        odd_sum = 0.0
        n = 1.0
        while True:
            n += 2.0
            term = math.pow(n, -s)
            odd_sum += term
            if term / odd_sum <= _UNIT_ROUNDOFF:
                break
        two_power = math.pow(2.0, -s)
        return (odd_sum + two_power) / (1.0 - two_power)


@numba.njit
def _approximate_digamma(y: float) -> float:
    """Return the digamma function ``psi(y)`` for ``y >= 1``, to a relative error of about 1e-6.

    The recurrence ``psi(y) = psi(y + 1) - 1/y`` (DLMF 5.5.2) moves ``y`` up to at least 6, where the first 3 terms of
    the asymptotic series (DLMF 5.11.2) apply.
    """
    shift = 0.0
    while y < 6.0:
        shift -= 1.0 / y
        y += 1.0
    return shift + math.log(y) - 0.5 / y - 1.0 / (12.0 * y * y)


@numba.njit
def _zeta_by_reflection(x: DoubleDouble) -> float:
    """Return ``zeta(x)`` for ``x < 0`` from the reflection formula, within 8 ulps, as Boost.Math arranges it.

    ``zeta(x) = 2*(2*pi)^(x - 1)*sin(pi*x/2)*Gamma(1 - x)*zeta(1 - x)`` (DLMF 25.4.2), with ``y = 1 - x``:

    - ``sin(pi*x/2)`` comes from `dd_sin_pi` at the double-double ``x/2``, so it keeps its relative accuracy next to the
      trivial zeros, and is exactly 0 at them;
    - ``y`` is rounded to float64, and ``Gamma(y)*(2*pi)^-y`` grows about as ``y^y``, so the rounding error
      ``y_error`` of ``y`` is corrected to first order, through the factor ``1 + y_error*(psi(y) - ln(2*pi))``;
      ``zeta(y)`` gets the exact ``1 - y``, which is ``x.hi``, as the argument `one_minus_s` of
      `_zeta_by_boost_approximations`;
    - ``math.pow(2*pi, -y)`` multiplies the rounding error of the float64 ``2*pi`` by ``y``, so the factor
      ``1 + y*_TWO_PI_RELATIVE_ERROR`` removes it.

    Above ``y = 170``, ``Gamma(y)`` overflows, so ``Gamma(y)`` is the product
    ``Gamma(y/2)*Gamma(y/2 + 1/2)*2^(y - 1)/sqrt(pi)`` (DLMF 5.5.5), each factor multiplied into the result one at a
    time, so that no intermediate product overflows; from ``y = 340`` on, ``zeta(x)`` overflows, and the result is
    infinite with the sign of the sine.
    """
    sine = dd_sin_pi(DoubleDouble(0.5 * x.hi, 0.5 * x.lo)).hi
    if sine == 0.0:
        return 0.0
    else:
        y_and_error = two_sum(1.0, -x.hi)
        y = y_and_error.hi
        y_error = y_and_error.lo - x.lo
        zeta_y = _zeta_by_boost_approximations(y, one_minus_s=x.hi)
        y_correction = 1.0 + y_error * (_approximate_digamma(y) - _LN_TWO_PI)
        if y <= 170.0:
            power = math.pow(math.tau, -y) * (1.0 + y * _TWO_PI_RELATIVE_ERROR)
            return 2.0 * sine * power * gamma_function(y) * zeta_y * y_correction
        elif y < 340.0:
            half_y = 0.5 * y
            power_at_half_y = math.pow(math.tau, -half_y) * (1.0 + half_y * _TWO_PI_RELATIVE_ERROR)
            # y/2 + 1/2 rounds where it crosses a power of 2; its rounding error is corrected to first order too
            half_y_plus_half = two_sum(half_y, 0.5)
            result = 2.0 * sine * zeta_y * y_correction / _SQRT_PI * math.pow(2.0, y - 1.0)
            result *= gamma_function(half_y) * power_at_half_y
            half_y_plus_half_correction = 1.0 + half_y_plus_half.lo * _approximate_digamma(half_y_plus_half.hi)
            return result * (gamma_function(half_y_plus_half.hi) * half_y_plus_half_correction * power_at_half_y)
        else:
            return sine * math.inf


@numba.njit
def _zeta_difference_by_euler_maclaurin(u: float, r: float) -> float:
    """Return ``zeta(r + u) - zeta(r)`` from the Euler-Maclaurin sum, for ``r`` and ``r + u`` from -2 on.

    With ``s = r + u`` and ``w = 11``, the same term of ``zeta(r)`` is subtracted from each term of ``zeta(s)`` in a
    form proportional to ``u``, so that no subtraction cancels next to ``u = 0``:

    - ``n^-s - n^-r = n^-r*expm1(-u*ln(n))``, for ``n`` from 2 to 10, and ``w^-s/2 - w^-r/2`` likewise;
    - ``w^(1 - s)/(s - 1) - w^(1 - r)/(r - 1) = w^(1 - r)*((r - 1)*expm1(-u*ln(w)) - u)/((r - 1)*(s - 1))``, which
      holds the pole at 1;
    - ``(s)_m*w^-s - (r)_m*w^-r = w^-r*((s)_m*expm1(-u*ln(w)) + ((s)_m - (r)_m))``, for each Bernoulli term, with
      ``(s)_m - (r)_m`` from the recurrence ``(s)_(m+1) - (r)_(m+1) = ((s)_m - (r)_m)*(s + m) + (r)_m*u``; where
      ``w^-u`` lies outside ``(1/2, 3/2)``, the 2 terms differ by enough to be subtracted as they are.

    For ``r`` from 1 on, every term has the sign of ``-u``, so the sum does not cancel. Below 1, it cancels by less than
    a factor of 2 for ``r`` from 0 on, and by up to a factor of about 500 at ``r = -2``.
    """
    s = r + u
    r_minus_one = r - 1.0
    s_minus_one = r_minus_one + u
    if r_minus_one == 0.0:
        return -math.inf
    elif s_minus_one == 0.0:
        return math.inf
    else:
        w = float(_EULER_MACLAURIN_N)
        # --- the terms n^-s - n^-r --------------
        total = 0.0
        for n in range(_EULER_MACLAURIN_N - 1, 1, -1):
            total += math.pow(float(n), -r) * math.expm1(-u * math.log(float(n)))
        # --- the expansion at w -----------------
        w_power = math.pow(w, -r)
        w_power_relative_change = math.expm1(-u * math.log(w))
        total += w * w_power * (r_minus_one * w_power_relative_change - u) / (r_minus_one * s_minus_one)
        total += 0.5 * w_power * w_power_relative_change
        rising_factorial_r = r
        rising_factorial_s = s
        rising_factorial_difference = u
        power = w_power / w
        # Where w^-u is far from 1, (s)_m*w_power_relative_change and (s)_m - (r)_m nearly cancel, while (s)_m*w^-u
        # and (r)_m do not.
        is_w_power_relative_change_small = abs(w_power_relative_change) < 0.5
        for j, factor in enumerate(_BERNOULLI_TERM_FACTORS):
            if is_w_power_relative_change_small:
                total += factor * power * (rising_factorial_s * w_power_relative_change + rising_factorial_difference)
            else:
                total += factor * power * (rising_factorial_s * (w_power_relative_change + 1.0) - rising_factorial_r)
            for m in (2.0 * j + 1.0, 2.0 * j + 2.0):
                rising_factorial_difference = rising_factorial_difference * (s + m) + rising_factorial_r * u
                rising_factorial_r *= r + m
                rising_factorial_s *= s + m
            power /= w * w
        return total
