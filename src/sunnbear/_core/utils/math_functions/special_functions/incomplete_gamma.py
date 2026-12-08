"""This module holds the regularized incomplete gamma function ``P(a, x)`` and its complement ``Q(a, x)``.

``P(a, x)`` is the integral of ``t^(a-1)*exp(-t)`` over ``t`` from 0 to ``x``, divided by ``Gamma(a)``, and
``Q(a, x) = 1 - P(a, x)`` is the same integral from ``x`` to infinity. Both functions take ``a >= 0`` and ``x >= 0``,
and return NaN outside that domain and where ``a`` and ``x`` are both 0 or both infinite.

The docstrings below cite equations of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov),
which calls ``P`` and ``Q`` the normalized incomplete gamma functions (8.2.4); "regularized" is another name for the
same 2 functions.

Where the value of a function is small, that function computes the value directly, not as 1 minus the other function,
so that the value keeps its relative precision there; a caller that needs ``1 - P(a, x)`` next to ``P = 1`` calls the
complement, because the subtraction would cancel.

The arguments select 1 of 4 methods:

- a power series of ``P``, where ``x`` is small against ``a``;
- a power series of ``Q``, where ``a`` and ``x`` are both small;
- a continued fraction of ``Q``, where ``x`` is large against ``a``;
- an asymptotic series in powers of ``1/a``, where ``a`` is large and ``x`` is close to ``a``.

The relative error of either function is about 1e-13 for an ``a`` up to 50, also far in a tail. It grows with ``a``,
to a few times 1e-13 at ``a = 1000``: far from ``x = a`` the functions add logarithms of the size of
``a*log(x)``, and the rounding errors of those logarithms carry over to the value. A value below the smallest float64
is 0.
"""

# These functions are ported from C++ code under the BSD 3-Clause license, © 2024 SciPy, itself translated from the
# Cephes Math Library, © Stephen L. Moshier. The Lanczos coefficients come from Boost, © 2006 John Maddock, under the
# Boost Software License 1.0. THIRD_PARTY_NOTICES.md holds the copyright and license notices of both.
#
# The port differs from the C++ code in 4 ways, none of which changes the arithmetic of a series or of the fraction:
# - `math.gamma` and `math.lgamma` replace the C++ code's own gamma functions, and 1/Gamma(a) of a tiny a is a itself;
# - `_ZETA_AT_INTEGERS` replaces the C++ code's zeta function, which the Taylor series of lgamma(1 + x) only calls at
#   the integers;
# - each loop checks its iteration limit in the same condition as its convergence test, and the asymptotic series
#   computes the powers of eta anew for each coefficient, so that a test can reach every branch;
# - an a so large that a*log(x) overflows is handled before any logarithm is taken, because `math.lgamma` raises there
#   in plain Python, where the C++ code's gamma function returns infinity.

import math
import sys

import numba

from sunnbear._core.utils.math_functions.elementary_functions import log1p_minus_argument

from .incomplete_gamma_asymptotic_coefficients import ASYMPTOTIC_SERIES_COEFFICIENTS

_MACHEP = 1.1102230246251565404236316680908203125e-16  # 2^-53
_MAXLOG = 7.097827128933839730962063185871e2  # log of the largest float64
_EULER = 0.577215664901532860606512090082402431  # Euler's constant
# From this value of a on, a*log(x) and lgamma(a) can overflow.
_LOWEST_A_OF_OVERFLOW = sys.float_info.max / _MAXLOG

# These 4 constants bound the region where the functions use the asymptotic series: a above `_SMALL_A` with |x - a|/a
# below `_SMALL_A_RATIO`, or a above `_LARGE_A` with |x - a|/a below `_LARGE_A_RATIO_TIMES_SQRT_A/sqrt(a)`.
_SMALL_A = 20.0
_LARGE_A = 200.0
_SMALL_A_RATIO = 0.3
_LARGE_A_RATIO_TIMES_SQRT_A = 4.5

# Each power series and the continued fraction stop after this number of terms at the latest.
_MAX_N_TERMS = 2000
# The continued fraction rescales its numerators and denominators by `_BIGINV` once a numerator exceeds `_BIG`, so
# that they do not overflow.
_BIG = 4.503599627370496e15  # 2^52
_BIGINV = 2.22044604925031308085e-16  # 2^-52

# fmt: off
# `_LANCZOS_G` and the 2 coefficient tuples define the Lanczos approximation of the gamma function with 13 terms, with
# the Lanczos sum multiplied by exp(-g), where g is `_LANCZOS_G`. Each tuple holds a polynomial's coefficients from the
# highest power down.
_LANCZOS_G = 6.024680040776729583740234375
_LANCZOS_NUM = (
    0.006061842346248906525783753964555936883222, 0.5098416655656676188125178644804694509993,
    19.51992788247617482847860966235652136208, 449.9445569063168119446858607650988409623,
    6955.999602515376140356310115515198987526, 75999.29304014542649875303443598909137092,
    601859.6171681098786670226533699352302507, 3481712.15498064590882071018964774556468,
    14605578.08768506808414169982791359218571, 43338889.32467613834773723740590533316085,
    86363131.28813859145546927288977868422342, 103794043.1163445451906271053616070238554,
    56906521.91347156388090791033559122686859,
)
_LANCZOS_DENOM = (
    1.0, 66.0, 1925.0, 32670.0, 357423.0, 2637558.0, 13339535.0, 45995730.0, 105258076.0, 150917976.0, 120543840.0,
    39916800.0, 0.0,
)
# `_ZETA_AT_INTEGERS[n - 2]` is the Riemann zeta function at the integer n, from 2 up to the last n at which it
# differs from 1 in float64.
_ZETA_AT_INTEGERS = (
    1.6449340668482264, 1.2020569031595942, 1.0823232337111381, 1.03692775514337, 1.0173430619844492,
    1.008349277381923, 1.0040773561979444, 1.0020083928260821, 1.000994575127818, 1.0004941886041194,
    1.000246086553308, 1.0001227133475785, 1.0000612481350588, 1.000030588236307, 1.0000152822594086,
    1.0000076371976379, 1.000003817293265, 1.0000019082127165, 1.0000009539620338, 1.0000004769329869,
    1.0000002384505027, 1.000000119219926, 1.000000059608189, 1.0000000298035034, 1.0000000149015549,
    1.0000000074507118, 1.000000003725334, 1.0000000018626598, 1.0000000009313275, 1.0000000004656628,
    1.000000000232831, 1.0000000001164155, 1.0000000000582077, 1.0000000000291038, 1.000000000014552,
    1.000000000007276, 1.000000000003638, 1.000000000001819, 1.0000000000009095, 1.0000000000004547,
    1.0000000000002274, 1.0000000000001137, 1.0000000000000568, 1.0000000000000284, 1.0000000000000142,
    1.000000000000007, 1.0000000000000036, 1.0000000000000018, 1.0000000000000009, 1.0000000000000004,
    1.0000000000000002, 1.0000000000000002,
)
# fmt: on


# ==================================================================================================
#  Regularized incomplete gamma functions
# ==================================================================================================
@numba.njit
def regularized_incomplete_gamma(a: float, x: float) -> float:
    """Return ``P(a, x)``, the regularized lower incomplete gamma function, for ``a >= 0`` and ``x >= 0``.

    The function returns NaN outside that domain and where ``a`` and ``x`` are both 0 or both infinite.
    """
    if not (0.0 < a < math.inf and 0.0 < x < math.inf):
        return _value_outside_open_domain(a, x)
    elif _is_in_asymptotic_region(a, x):
        return _by_asymptotic_series(a, x, False)
    elif (x > 1.0 and x > a) or a < _MACHEP:
        # P is not small here, so the subtraction does not cancel. For a tiny a, Q is about a*E1(x) (DLMF 8.4.4), which
        # is at most about 746*a even at the smallest positive float64 x, so P is close to 1.
        return 1.0 - regularized_incomplete_gamma_complement(a, x)
    else:
        return _by_power_series(a, x)


@numba.njit
def regularized_incomplete_gamma_complement(a: float, x: float) -> float:
    """Return ``Q(a, x) = 1 - P(a, x)``, the regularized upper incomplete gamma function, for ``a >= 0`` and ``x >= 0``.

    The function returns NaN outside that domain and where ``a`` and ``x`` are both 0 or both infinite. Where ``Q`` is
    small, the function computes it without subtracting ``P`` from 1, so that it keeps its relative precision.
    """
    if not (0.0 < a < math.inf and 0.0 < x < math.inf):
        return 1.0 - _value_outside_open_domain(a, x)
    elif _is_in_asymptotic_region(a, x):
        return _by_asymptotic_series(a, x, True)
    # Each branch below computes Q directly where Q is the smaller of the 2 functions, and as 1 - P where P is. The 3
    # thresholds on a follow the line along which P is about 0.6, so the subtraction never loses more than 2 bits.
    elif x > 1.1:
        if x < a:
            return 1.0 - _by_power_series(a, x)
        else:
            return _complement_by_continued_fraction(a, x)
    elif x <= 0.5:
        # for a small x, P is about x^a/Gamma(a + 1), which is small unless a is small too
        if -0.4 / math.log(x) < a:
            return 1.0 - _by_power_series(a, x)
        else:
            return _complement_by_power_series(a, x)
    else:
        if x * 1.1 < a:
            return 1.0 - _by_power_series(a, x)
        else:
            return _complement_by_power_series(a, x)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _value_outside_open_domain(a: float, x: float) -> float:
    """Return ``P(a, x)`` where ``a`` or ``x`` is 0 or infinite, and NaN where either is NaN or negative."""
    if math.isnan(a) or math.isnan(x) or a < 0.0 or x < 0.0:
        return math.nan
    elif a == 0.0:
        if x > 0.0:
            return 1.0
        else:
            return math.nan
    elif x == 0.0:
        return 0.0
    elif math.isinf(a):
        if math.isinf(x):
            return math.nan
        else:
            return 0.0
    else:
        return 1.0


@numba.njit
def _is_in_asymptotic_region(a: float, x: float) -> bool:
    """Return whether ``a`` is large and ``x`` close enough to ``a`` for the asymptotic series."""
    relative_distance = abs(x - a) / a
    if _SMALL_A < a < _LARGE_A:
        return relative_distance < _SMALL_A_RATIO
    elif a > _LARGE_A:
        return relative_distance < _LARGE_A_RATIO_TIMES_SQRT_A / math.sqrt(a)
    else:
        return False


@numba.njit
def _by_power_series(a: float, x: float) -> float:
    """Return ``P(a, x)`` by its power series in ``x`` (DLMF 8.11.4)."""
    ax = _power_exp_over_gamma(a, x)
    if ax == 0.0:
        return 0.0
    else:
        # c is the term x^n/((a + 1)*(a + 2)*...*(a + n)), and total the sum of the terms from n = 0 on
        r = a
        c = 1.0
        total = 1.0
        n_terms = 0
        while True:
            r += 1.0
            c *= x / r
            total += c
            n_terms += 1
            if c <= _MACHEP * total or n_terms >= _MAX_N_TERMS:
                break
        return total * ax / a


@numba.njit
def _complement_by_power_series(a: float, x: float) -> float:
    """Return ``Q(a, x)`` by a power series in ``x`` (DLMF 8.7.3), written so that it does not cancel for a small ``a``.

    ``Q`` is ``1 - x^a/Gamma(a + 1)`` minus a series. The function computes the first part as minus ``expm1`` of
    ``a*log(x) - lgamma(a + 1)``, which keeps its precision where that exponent is small.
    """
    # fac is (-x)^n/n!, and total the sum of fac/(a + n) from n = 1 on
    fac = 1.0
    total = 0.0
    n = 1
    while True:
        fac *= -x / n
        term = fac / (a + n)
        total += term
        n += 1
        if abs(term) <= _MACHEP * abs(total) or n >= _MAX_N_TERMS:
            break
    # term is 1 - x^a/Gamma(a + 1); the series is then scaled by a*x^a/Gamma(a + 1) = x^a/Gamma(a)
    logx = math.log(x)
    term = -math.expm1(a * logx - _log_gamma_1p(a))
    if a < _MACHEP:
        # 1/Gamma(a) and a agree to float64's precision here (DLMF 5.7.1)
        return term - math.exp(a * logx) * a * total
    else:
        return term - math.exp(a * logx - math.lgamma(a)) * total


@numba.njit
def _complement_by_continued_fraction(a: float, x: float) -> float:
    """Return ``Q(a, x)`` by its continued fraction (DLMF 8.9.2)."""
    ax = _power_exp_over_gamma(a, x)
    if ax == 0.0:
        return 0.0
    else:
        # pk/qk is the k-th convergent of the fraction; pkm1/qkm1 and pkm2/qkm2 are the 2 convergents before it
        y = 1.0 - a
        z = x - a + 2.0
        c = 0.0
        pkm2 = 1.0
        qkm2 = x
        pkm1 = x + 1.0
        qkm1 = z * x
        convergent = pkm1 / qkm1
        n_terms = 0
        while True:
            # the 3-term recurrence gives the next numerator and denominator
            c += 1.0
            y += 1.0
            z += 2.0
            yc = y * c
            pk = pkm1 * z - pkm2 * yc
            qk = qkm1 * z - qkm2 * yc
            # t is the relative change of the convergent; a denominator of 0 gives no convergent, and the fraction
            # goes on
            if qk != 0.0:
                r = pk / qk
                t = abs((convergent - r) / r)
                convergent = r
            else:
                t = 1.0
            pkm2 = pkm1
            pkm1 = pk
            qkm2 = qkm1
            qkm1 = qk
            # numerators and denominators grow without bound; scaling all 4 by the same factor leaves the convergents
            # as they are
            if abs(pk) > _BIG:
                pkm2 *= _BIGINV
                pkm1 *= _BIGINV
                qkm2 *= _BIGINV
                qkm1 *= _BIGINV
            n_terms += 1
            if t <= _MACHEP or n_terms >= _MAX_N_TERMS:
                break
        return convergent * ax


@numba.njit
def _by_asymptotic_series(a: float, x: float, is_complement: bool) -> float:
    """Return ``P(a, x)``, or ``Q(a, x)`` if `is_complement`, by the uniform asymptotic series (DLMF 8.12.3, 8.12.4).

    The leading term is a normal tail, ``erfc(s*eta*sqrt(a/2))/2``, with ``s = -1`` for ``P`` and ``s = 1`` for ``Q``,
    and ``eta`` the signed root of ``2*(x/a - 1 - log(x/a))``. The series corrects the leading term with a sum over
    ``k`` of ``c_k(eta)/a^k``, and stops at the term that no longer changes the sum, or that exceeds the term before it.
    """
    if is_complement:
        sgn = 1.0
    else:
        sgn = -1.0
    # eta^2/2 = x/a - 1 - log(x/a), computed from sigma = x/a - 1 without cancellation; eta has the sign of sigma
    lambda_ = x / a
    sigma = (x - a) / a
    if lambda_ > 1.0:
        eta = math.sqrt(-2.0 * log1p_minus_argument(sigma))
    elif lambda_ < 1.0:
        eta = -math.sqrt(-2.0 * log1p_minus_argument(sigma))
    else:
        eta = 0.0
    res = 0.5 * math.erfc(sgn * eta * math.sqrt(a / 2.0))

    # total sums the terms c_k(eta)/a^k, with afac = 1/a^k
    total = 0.0
    afac = 1.0
    absoldterm = math.inf
    k = 0
    while True:
        term = _asymptotic_series_coefficient(k, eta) * afac
        absterm = abs(term)
        # the series is asymptotic: from the term that exceeds the term before it, more terms make the sum worse
        if absterm > absoldterm:
            break
        total += term
        absoldterm = absterm
        afac /= a
        k += 1
        if absterm < _MACHEP * abs(total) or k >= len(ASYMPTOTIC_SERIES_COEFFICIENTS):
            break
    return res + sgn * math.exp(-0.5 * a * eta * eta) * total / math.sqrt(2.0 * math.pi * a)


@numba.njit
def _asymptotic_series_coefficient(k: int, eta: float) -> float:
    """Return ``c_k(eta)`` of the asymptotic series, by its power series in ``eta``."""
    coefficients = ASYMPTOTIC_SERIES_COEFFICIENTS[k]
    ck = coefficients[0]
    etapow = 1.0
    n = 1
    while True:
        etapow *= eta
        ckterm = coefficients[n] * etapow
        ck += ckterm
        n += 1
        if abs(ckterm) < _MACHEP * abs(ck) or n >= len(coefficients):
            break
    return ck


@numba.njit
def _power_exp_over_gamma(a: float, x: float) -> float:
    """Return ``x^a * exp(-x) / Gamma(a)``, the factor shared by the power series of ``P`` and the fraction of ``Q``.

    Where ``x`` is close to ``a``, the 3 factors are huge or tiny while their product is not, so the function combines
    them through the Lanczos approximation of ``Gamma(a)``; elsewhere it adds their logarithms.
    """
    if abs(a - x) > 0.4 * abs(a):
        if a < _MACHEP:
            # 1/Gamma(a) and a agree to float64's precision here (DLMF 5.7.1); exp(-lgamma(a)) would lose precision
            return math.exp(a * math.log(x) - x) * a
        elif a >= _LOWEST_A_OF_OVERFLOW:
            # the factor underflows for every x this far from a, and a*log(x) or lgamma(a) would overflow
            return 0.0
        else:
            # ax is at most log(sqrt(a)) - a/16 here (DLMF 5.6.1), so exp(ax) cannot overflow
            ax = a * math.log(x) - x - math.lgamma(a)
            if ax < -_MAXLOG:
                return 0.0
            else:
                return math.exp(ax)
    else:
        fac = a + _LANCZOS_G - 0.5
        res = math.sqrt(fac / math.e) / _lanczos_sum_expg_scaled(a)
        if a < 200.0 and x < 200.0:
            return res * math.exp(a - x) * (x / fac) ** a
        else:
            # from 200 on, exp(a - x) and (x/fac)^a can overflow or underflow while their product does not, so the
            # product is formed from its logarithm
            num = x - a - _LANCZOS_G + 0.5
            return res * math.exp(a * log1p_minus_argument(num / fac) + x * (0.5 - _LANCZOS_G) / fac)


@numba.njit
def _lanczos_sum_expg_scaled(x: float) -> float:
    """Return the Lanczos sum at ``x``, scaled by ``exp(-g)``.

    The sum is the ratio of the polynomials of `_LANCZOS_NUM` and `_LANCZOS_DENOM`. Above ``|x| = 1`` the function
    evaluates both polynomials in ``1/x``, so that no power of ``x`` overflows.
    """
    if abs(x) > 1.0:
        y = 1.0 / x
        num = _LANCZOS_NUM[12]
        denom = _LANCZOS_DENOM[12]
        for i in range(11, -1, -1):
            num = num * y + _LANCZOS_NUM[i]
            denom = denom * y + _LANCZOS_DENOM[i]
        return num / denom
    else:
        num = _LANCZOS_NUM[0]
        denom = _LANCZOS_DENOM[0]
        for i in range(1, 13):
            num = num * x + _LANCZOS_NUM[i]
            denom = denom * x + _LANCZOS_DENOM[i]
        return num / denom


@numba.njit
def _log_gamma_1p(x: float) -> float:
    """Return ``lgamma(1 + x)``, with full precision next to ``x = 0`` and ``x = 1``, where it is close to 0."""
    if abs(x) <= 0.5:
        return _log_gamma_1p_taylor(x)
    elif abs(x - 1.0) < 0.5:
        return math.log(x) + _log_gamma_1p_taylor(x - 1.0)
    else:
        return math.lgamma(x + 1.0)


@numba.njit
def _log_gamma_1p_taylor(x: float) -> float:
    """Return ``lgamma(1 + x)`` for ``|x| <= 0.5``, by its Taylor series around ``x = 0``.

    The series is ``-gamma*x + zeta(2)*x^2/2 - zeta(3)*x^3/3 + ...``, with ``gamma`` Euler's constant. Its terms shrink
    by a factor 2 or more, so it reaches float64 precision before it uses up the tabulated zeta values.
    """
    res = -_EULER * x
    xfac = -x
    n = 2
    while True:
        xfac *= -x
        coeff = _ZETA_AT_INTEGERS[n - 2] * xfac / n
        res += coeff
        n += 1
        if abs(coeff) <= _MACHEP * abs(res) or n - 2 >= len(_ZETA_AT_INTEGERS):
            break
    return res
