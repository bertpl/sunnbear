"""This module holds the regularized incomplete beta function ``I_x(a, b)`` and its complement ``1 - I_x(a, b)``.

``I_x(a, b)`` is the integral of ``t^(a-1)*(1-t)^(b-1)`` over ``t`` from 0 to ``x``, divided by the beta function
``B(a, b)``. Both functions take ``a > 0``, ``b > 0`` and ``0 <= x <= 1``, and return NaN outside that domain.

The complement is the same function from the other end, ``1 - I_x(a, b) = I_(1-x)(b, a)``. Each function computes its
own value where that value is small, so that it keeps its relative precision there; a caller that needs
``1 - I_x(a, b)`` next to ``I = 1`` calls the complement, because the subtraction would cancel.

Below the mean ``a/(a + b)``, a value comes from a power series in ``x`` where ``b*x`` is small, and from 1 of 2
continued fractions elsewhere; above the mean, it is 1 minus the value from the other end.
"""

# These functions are ported from C++ code under the BSD 3-Clause license, © 2024 SciPy, itself translated from the
# Cephes Math Library, © Stephen L. Moshier; THIRD_PARTY_NOTICES.md holds that code's copyright and license notice.

import math
import sys

import numba

_MACHEP = 1.1102230246251565404236316680908203125e-16  # 2^-53
_MAXLOG = 7.097827128933839730962063185871e2  # log of the largest float64
_MINLOG = -7.451332191019412076235245305675398106812e2  # log(2^-1075), below which exp underflows to 0
_MAXGAM = 171.624376956302725  # the largest argument at which the gamma function is finite in float64

_FLOAT_MIN = sys.float_info.min  # the smallest normal float64

# A continued fraction stops after this number of steps at the latest.
_MAX_N_STEPS = 300
# A continued fraction rescales its numerators and denominators by `_BIGINV` once they exceed `_BIG`, and by `_BIG` once
# they drop below `_BIGINV`, so that they neither overflow nor underflow.
_BIG = 4.503599627370496e15  # 2^52
_BIGINV = 2.22044604925031308085e-16  # 2^-52

# `_log_beta` uses the asymptotic expansion where the larger argument exceeds this value and this multiple of the
# smaller one.
_LOG_BETA_ASYMPTOTIC_FACTOR = 1e6


# ==================================================================================================
#  Regularized incomplete beta functions
# ==================================================================================================
@numba.njit
def regularized_incomplete_beta(a: float, b: float, x: float) -> float:
    """Return ``I_x(a, b)``, the regularized incomplete beta function, for ``a > 0``, ``b > 0`` and ``0 <= x <= 1``."""
    return _incomplete_beta_from_both_ends(a, b, x, 1.0 - x)


@numba.njit
def regularized_incomplete_beta_complement(a: float, b: float, x: float) -> float:
    """Return ``1 - I_x(a, b)``, for ``a > 0``, ``b > 0`` and ``0 <= x <= 1``.

    Where the complement is small, the function computes it without subtracting ``I`` from 1, so that it keeps its
    relative precision.
    """
    return _incomplete_beta_from_both_ends(b, a, 1.0 - x, x)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _incomplete_beta_from_both_ends(a: float, b: float, x: float, xc: float) -> float:
    """Return ``I_x(a, b)``, given ``x`` and ``xc = 1 - x``.

    The caller passes both, because either can be the one that it knows exactly: ``1 - x`` computed from a rounded ``x``
    next to 1 has lost the digits of the distance to 1.
    """
    if not (a > 0.0 and b > 0.0 and 0.0 <= x <= 1.0):
        return math.nan
    elif x == 0.0:
        return 0.0
    elif x == 1.0:
        return 1.0
    elif b * x <= 1.0 and x <= 0.95:
        return _by_power_series(a, b, x)
    elif x > a / (a + b):
        # x lies above the mean, so the value from the other end, I_xc(b, a), is the smaller one
        if a * xc <= 1.0 and xc <= 0.95:
            t = _by_power_series(b, a, xc)
        else:
            t = _by_continued_fraction(b, a, xc, x)
        if t <= _MACHEP:
            return 1.0 - _MACHEP
        else:
            return 1.0 - t
    else:
        return _by_continued_fraction(a, b, x, xc)


@numba.njit
def _by_power_series(a: float, b: float, x: float) -> float:
    """Return ``I_x(a, b)`` by its power series in ``x``, for a small ``b*x`` and an ``x`` not too close to 1."""
    ai = 1.0 / a
    u = (1.0 - b) * x
    v = u / (a + 1.0)
    t1 = v
    t = u
    n = 2.0
    s = 0.0
    z = _MACHEP * ai
    while abs(v) > z:
        u = (n - b) * x / n
        t *= u
        v = t / (a + n)
        s += v
        n += 1.0
    s += t1
    s += ai

    u = a * math.log(x)
    if a + b < _MAXGAM and abs(u) < _MAXLOG:
        t = 1.0 / _beta(a, b)
        return (s * t) * x**a
    else:
        # x^a or B(a, b) would overflow or underflow, so the factors are combined through their logarithms
        t = -_log_beta(a, b) + u + math.log(s)
        if t < _MINLOG:
            return 0.0
        else:
            return math.exp(t)


@numba.njit
def _by_continued_fraction(a: float, b: float, x: float, xc: float) -> float:
    """Return ``I_x(a, b)`` by a continued fraction, for an ``x`` up to the mean ``a/(a + b)``, with ``xc = 1 - x``.

    The value is the fraction times ``x^a * xc^b / (a*B(a, b))``. Of the 2 fractions, the one in ``x`` converges faster
    below the mode of the integrand, and the one in ``x/xc`` above it.
    """
    if x * (a + b - 2.0) - (a - 1.0) < 0.0:
        w = _continued_fraction(a, b, x, True)
    else:
        w = _continued_fraction(a, b, x / xc, False) / xc

    y = a * math.log(x)
    t = b * math.log(xc)
    if a + b < _MAXGAM and abs(y) < _MAXLOG and abs(t) < _MAXLOG:
        t = xc**b
        t *= x**a
        t /= a
        t *= w
        t *= 1.0 / _beta(a, b)
        return t
    else:
        # a power or B(a, b) would overflow or underflow, so the factors are combined through their logarithms
        y += t - _log_beta(a, b)
        y += math.log(w / a)
        if y < _MINLOG:
            return 0.0
        else:
            return math.exp(y)


@numba.njit
def _continued_fraction(a: float, b: float, z: float, is_fraction_in_x: bool) -> float:
    """Return the value of 1 of the 2 continued fractions of the incomplete beta function at ``z``.

    The 2 fractions share their recurrence and differ in 2 of its 8 coefficients: the fraction in ``x`` runs ``a + b``
    upward and ``b - 1`` downward, and the fraction in ``x/(1 - x)`` has those 2 exchanged. Each step of the loop adds
    2 partial quotients. A step whose denominator or whose convergent is 0 leaves the value as it is and counts as not
    converged.
    """
    if is_fraction_in_x:
        k2 = a + b
        k2_step = 1.0
        k6 = b - 1.0
        k6_step = -1.0
    else:
        k2 = b - 1.0
        k2_step = -1.0
        k6 = a + b
        k6_step = 1.0
    k1 = a
    k3 = a
    k4 = a + 1.0
    k5 = 1.0
    k7 = a + 1.0
    k8 = a + 2.0

    pkm2 = 0.0
    qkm2 = 1.0
    pkm1 = 1.0
    qkm1 = 1.0
    convergent = 1.0
    thresh = 3.0 * _MACHEP
    n_steps = 0
    while True:
        xk = -(z * k1 * k2) / (k3 * k4)
        pk = pkm1 + pkm2 * xk
        qk = qkm1 + qkm2 * xk
        pkm2 = pkm1
        pkm1 = pk
        qkm2 = qkm1
        qkm1 = qk

        xk = (z * k5 * k6) / (k7 * k8)
        pk = pkm1 + pkm2 * xk
        qk = qkm1 + qkm2 * xk
        pkm2 = pkm1
        pkm1 = pk
        qkm2 = qkm1
        qkm1 = qk

        if qk != 0.0 and pk != 0.0:
            r = pk / qk
            t = abs((convergent - r) / r)
            convergent = r
        else:
            t = 1.0

        k1 += 1.0
        k2 += k2_step
        k3 += 2.0
        k4 += 2.0
        k5 += 1.0
        k6 += k6_step
        k7 += 2.0
        k8 += 2.0
        if abs(qk) + abs(pk) > _BIG:
            pkm2 *= _BIGINV
            pkm1 *= _BIGINV
            qkm2 *= _BIGINV
            qkm1 *= _BIGINV
        if abs(qk) < _BIGINV or abs(pk) < _BIGINV:
            pkm2 *= _BIG
            pkm1 *= _BIG
            qkm2 *= _BIG
            qkm1 *= _BIG
        n_steps += 1
        if t < thresh or n_steps >= _MAX_N_STEPS:
            break
    return convergent


@numba.njit
def _beta(a: float, b: float) -> float:
    """Return the beta function ``B(a, b) = Gamma(a)*Gamma(b)/Gamma(a + b)``, for ``a + b`` below `_MAXGAM`."""
    y = 1.0 / math.gamma(a + b)
    gamma_a = math.gamma(a)
    gamma_b = math.gamma(b)
    # the first product is the one closer to 1, so that no intermediate value overflows or underflows
    if abs(abs(gamma_a * y) - 1.0) > abs(abs(gamma_b * y) - 1.0):
        y = gamma_b * y
        y *= gamma_a
    else:
        y = gamma_a * y
        y *= gamma_b
    return y


@numba.njit
def _log_beta(a: float, b: float) -> float:
    """Return the logarithm of the beta function ``B(a, b)``, for ``a > 0`` and ``b > 0``."""
    if a < b:
        a, b = b, a
    if a > _LOG_BETA_ASYMPTOTIC_FACTOR * b and a > _LOG_BETA_ASYMPTOTIC_FACTOR:
        # lgamma(a + b) - lgamma(a) would cancel, so log B comes from its expansion in b/a and (1 - b)/a
        t = b / a
        u = (1.0 - b) / a
        r = math.lgamma(b) - b * math.log(a)
        r += t * (1.0 - b) / 2.0
        r += t * u * (1.0 - 2.0 * b) / 12.0
        r += -t * t * u * (1.0 - b) / 12.0
        return r
    elif a + b >= _MAXGAM or b < _FLOAT_MIN:
        # a gamma value would overflow
        y = math.lgamma(a + b)
        y = math.lgamma(b) - y
        return math.lgamma(a) + y
    else:
        return math.log(_beta(a, b))
