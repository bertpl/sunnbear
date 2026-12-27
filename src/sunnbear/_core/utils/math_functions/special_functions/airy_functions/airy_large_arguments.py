"""This module computes the Airy functions and their derivatives for a large ``|x|``.

It has 1 function for the waves, 1 for the tail and 1 for the growth. With ``zeta = 2/3*|x|^(3/2)``:

- `airy_functions_and_derivatives_on_waves`: all 4 functions on the negative side, as an amplitude times the sine or
  cosine of a phase close to ``zeta``;
- `airy_ai_and_derivative_on_tail`: ``Ai`` and ``Ai'`` on the positive side, where both approach 0 like ``exp(-zeta)``;
- `airy_bi_and_derivative_on_growth`: ``Bi`` and ``Bi'`` on the positive side, where both grow like ``exp(zeta)``.
"""

# The function `_steed_continued_fraction_minus_1` is ported from C++ code under the Boost Software License 1.0,
# Copyright (c) 2006 Xiaogang Zhang and Copyright (c) 2024 Matt Borland; THIRD_PARTY_NOTICES.md holds that code's
# copyright and license notice.

import math

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
    DoubleDouble,
    dd_add,
    dd_add_float,
    dd_div_float,
    dd_mul_float,
    dd_sqrt,
    dd_sub,
)

# Above these x, Ai and Ai' are 0, because they are smaller than the smallest subnormal float64, and Bi and Bi'
# overflow.
_AI_MAX_EVALUATED_X = 110.0
_BI_MAX_EVALUATED_X = 105.0
_INVERSE_SQRT_PI = 0.5641895835477563
# The asymptotic series and Steed's continued fraction stop once a term is below this value.
_TOLERANCE = 2.0**-60


@numba.njit
def airy_functions_and_derivatives_on_waves(x: float) -> tuple[float, float, float, float]:
    """Return ``Ai(x)``, ``Ai'(x)``, ``Bi(x)`` and ``Bi'(x)`` for ``x`` from -1e10 to -11.5.

    With the moduli ``M`` and ``N`` and the phases ``theta`` and ``phi``, ``Ai = M*sin(theta)``, ``Bi = M*cos(theta)``,
    ``Ai' = N*sin(phi)`` and ``Bi' = N*cos(phi)`` (DLMF 9.8.1, 9.8.2, 9.8.5 and 9.8.6).
    """
    zeta = _exponent_zeta(-x)
    # these sums multiply the sine and the cosine of zeta - pi/4 in DLMF 9.7.9 to 9.7.12
    u_even, u_odd, v_even, v_odd = _asymptotic_series(zeta.hi, sign_of_x=-1.0)
    # the phases are double-doubles, because rounding a large phase to a float64 would move the zeros of the waves
    quarter_pi = dd_mul_float(DD_PI, 0.25)
    theta = dd_add_float(dd_add(zeta, quarter_pi), -math.atan2(u_odd, u_even))
    phi = dd_add_float(dd_sub(zeta, quarter_pi), -math.atan2(v_odd, v_even))
    # m and n are the moduli M and N
    fourth_root = math.sqrt(math.sqrt(-x))
    m = _INVERSE_SQRT_PI / fourth_root * math.hypot(u_even, u_odd)
    n = _INVERSE_SQRT_PI * fourth_root * math.hypot(v_even, v_odd)
    sin_theta, cos_theta = _sine_and_cosine(theta)
    sin_phi, cos_phi = _sine_and_cosine(phi)
    return m * sin_theta, n * sin_phi, m * cos_theta, n * cos_phi


@numba.njit
def airy_ai_and_derivative_on_tail(x: float) -> tuple[float, float]:
    """Return ``Ai(x)`` and ``Ai'(x)`` for ``x > 8``; both are 0 above 110.

    ``Ai(x) = sqrt(x/3)/pi*K_(1/3)(zeta)`` and ``Ai'(x) = -x/(sqrt(3)*pi)*K_(2/3)(zeta)`` (DLMF 9.6.2 and 9.6.3), with
    the modified Bessel functions ``K`` from Steed's continued fraction.
    """
    if x > _AI_MAX_EVALUATED_X:
        return 0.0, 0.0
    zeta = _exponent_zeta(x)
    fourth_root = math.sqrt(math.sqrt(x))
    # exp(-zeta) is applied as 2 factors, so that only the last product can be subnormal; 1 - zeta.lo corrects for the
    # low part of zeta
    exp_of_minus_half_zeta = math.exp(-0.5 * zeta.hi)
    factor = 0.5 * _INVERSE_SQRT_PI * exp_of_minus_half_zeta * (1.0 - zeta.lo)
    ai = factor / (fourth_root * (1.0 + _steed_continued_fraction_minus_1(1.0 / 3.0, zeta.hi)))
    ai_derivative = -factor * fourth_root / (1.0 + _steed_continued_fraction_minus_1(2.0 / 3.0, zeta.hi))
    return ai * exp_of_minus_half_zeta, ai_derivative * exp_of_minus_half_zeta


@numba.njit
def airy_bi_and_derivative_on_growth(x: float) -> tuple[float, float]:
    """Return ``Bi(x)`` and ``Bi'(x)`` for ``x > 10.5``, from DLMF 9.7.7 and 9.7.8; both are infinite above 105."""
    if x > _BI_MAX_EVALUATED_X:
        return math.inf, math.inf
    zeta = _exponent_zeta(x)
    u_even, u_odd, v_even, v_odd = _asymptotic_series(zeta.hi, sign_of_x=1.0)
    fourth_root = math.sqrt(math.sqrt(x))
    # exp(zeta) is applied as 2 factors, because it overflows before Bi does; 1 + zeta.lo corrects for the low part of
    # zeta
    exp_of_half_zeta = math.exp(0.5 * zeta.hi)
    factor = _INVERSE_SQRT_PI * exp_of_half_zeta * (1.0 + zeta.lo)
    bi = factor / fourth_root * (u_even + u_odd)
    bi_derivative = factor * fourth_root * (v_even + v_odd)
    return bi * exp_of_half_zeta, bi_derivative * exp_of_half_zeta


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _exponent_zeta(abs_x: float) -> DoubleDouble:
    """Return ``zeta = 2/3*|x|^(3/2)`` as a double-double.

    Rounding a large ``zeta`` to a float64 would shift ``exp(zeta)`` and the phase of the waves.
    """
    return dd_div_float(dd_mul_float(dd_sqrt(DoubleDouble(abs_x, 0.0)), 2.0 * abs_x), 3.0)


@numba.njit
def _asymptotic_series(zeta: float, sign_of_x: float) -> tuple[float, float, float, float]:
    """Return the sums of the asymptotic series of the Airy functions and their derivatives, for ``zeta > 22``.

    The series of the functions have the terms ``u_k/zeta^k`` and those of the derivatives ``v_k/zeta^k``, with
    ``u_0 = v_0 = 1``, ``u_k = (6*k - 5)*(6*k - 1)/(72*k)*u_(k-1)`` and ``v_k = -(6*k + 1)/(6*k - 1)*u_k`` (DLMF 9.7.2).
    For ``zeta > 22``, the terms fall below `_TOLERANCE` before they start to grow.

    Args:
        zeta: The exponent or phase ``2/3*|x|^(3/2)``.
        sign_of_x: 1 for the growth, at ``x > 0``, and -1 for the waves, at ``x < 0``. It is also the sign of each term
            relative to that of the term with ``k - 2``.

    Returns:
        The sums over the even and the odd ``k`` of the terms with ``u_k``, and then of those with ``v_k``.
    """
    u_term = 1.0
    u_even, u_odd, v_even, v_odd = 1.0, 0.0, 1.0, 0.0
    k = 0
    while abs(u_term) > _TOLERANCE:
        k += 1
        u_term *= (6.0 * k - 5.0) * (6.0 * k - 1.0) / (72.0 * k * zeta)
        if k % 2 == 0:
            u_term *= sign_of_x
        v_term = -(6.0 * k + 1.0) / (6.0 * k - 1.0) * u_term
        if k % 2 == 0:
            u_even += u_term
            v_even += v_term
        else:
            u_odd += u_term
            v_odd += v_term
    return u_even, u_odd, v_even, v_odd


@numba.njit
def _sine_and_cosine(phase: DoubleDouble) -> tuple[float, float]:
    """Return ``sin(phase)`` and ``cos(phase)`` for a ``phase`` from 0 to 1e15, both accurate next to their zeros."""
    # subtract the nearest multiple of pi/2, so that the remainder is at most about pi/4 in magnitude
    n = math.floor(phase.hi / (0.5 * math.pi) + 0.5)
    remainder = dd_sub(phase, dd_mul_float(DD_PI, 0.5 * n))
    sine_of_hi, cosine_of_hi = math.sin(remainder.hi), math.cos(remainder.hi)
    sine = sine_of_hi + cosine_of_hi * remainder.lo
    cosine = cosine_of_hi - sine_of_hi * remainder.lo
    # add the n quarter turns back
    if n % 2 == 1:
        sine, cosine = cosine, -sine
    if n % 4 >= 2:
        sine, cosine = -sine, -cosine
    return sine, cosine


@numba.njit
def _steed_continued_fraction_minus_1(nu: float, z: float) -> float:
    """Return ``S - 1`` for ``z > 2``, with ``S`` such that ``K_nu(z) = sqrt(pi/(2*z))*exp(-z)/S``.

    ``K_nu`` is the modified Bessel function of the 2nd kind. The function ports ``S`` of Boost.Math's ``CF2_ik`` in
    ``bessel_ik.hpp``, which sums Steed's continued fraction (I. J. Thompson and A. R. Barnett, Journal of Computational
    Physics 64 (1986) 490-509).

    The function sums ``S - 1``, because adding each term to 1 would round the sum at every step.
    """
    a = nu * nu - 0.25
    b = 2.0 * (z + 1.0)
    d = 1.0 / b
    delta = d
    previous, current = 0.0, 1.0
    c = -a
    q_sum = -a
    total = q_sum * delta
    k = 1
    while abs(q_sum * delta) > _TOLERANCE:
        k += 1
        a -= 2.0 * (k - 1)
        b += 2.0
        d = 1.0 / (b + a * d)
        delta *= b * d - 1.0
        previous, current = current, (previous - (b - 2.0) * current) / a
        c *= -a / k
        q_sum += c * current
        total += q_sum * delta
    return total
