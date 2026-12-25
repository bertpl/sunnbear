"""This module holds Hankel's expansion of the Bessel functions of the 1st and 2nd kind for a large argument.

The expansion gives ``J_nu(x)`` and ``Y_nu(x)`` as a modulus times the cosine and the sine of a phase ``w``.

Next to a zero, the cosine or sine of ``w`` is the sine of the small difference between ``w`` and the nearest multiple
of ``pi/2``; the module forms that difference in double-double arithmetic, so that it keeps its relative accuracy.

`hankel_min_x` gives the smallest ``x`` at which the expansion is accurate, ``max(28, nu^2/2)``:

- ``nu^2/2`` keeps every term of the series ``P`` and ``Q`` of DLMF 10.17.3, except the first, below about 1/2;
- the bound of 28 keeps the smallest term of the divergent series ``P`` and ``Q``, about ``exp(-2*x)``, below 1e-24:
  that term is the error of the phase, and so bounds the absolute error of the function next to a zero.

Sources:

- Boost.Math's ``bessel_jy.hpp``;
- the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/10).
"""
# `_hankel_series_rest` is ported from C++ code under the Boost Software License 1.0, Copyright (c) 2006 Xiaogang Zhang;
# THIRD_PARTY_NOTICES.md holds that code's copyright and license notice.

import math

import numba

from sunnbear._core.utils.double_double import (
    DD_PI,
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
)

_SQRT_2_OVER_PI = 0.7978845608028654
_HANKEL_MIN_X_FOR_SMALL_ORDERS = 28.0


@numba.njit
def hankel_min_x(nu: float) -> float:
    """Return the ``x`` from which Hankel's expansion of order ``nu`` applies: ``max(28, nu^2/2)``."""
    return max(_HANKEL_MIN_X_FOR_SMALL_ORDERS, 0.5 * nu * nu)


@numba.njit
def bessel_by_hankel_expansion(nu: float, x: float, is_second_kind: bool) -> float:
    """Return ``Y_nu(x)`` if `is_second_kind`, else ``J_nu(x)``, from Hankel's expansion, for ``x >= hankel_min_x(nu)``.

    ``J_nu(x) = sqrt(2/(pi*x))*R*cos(w)`` and ``Y_nu(x) = sqrt(2/(pi*x))*R*sin(w)``, with ``P = R*cos(phi)``,
    ``Q = R*sin(phi)`` and ``w = x - (nu/2 + 1/4)*pi + phi`` (DLMF 10.17.3, 10.17.4 and 10.18.4).

    Next to a zero, the result is, up to its sign, ``sqrt(2/(pi*x))*R`` times the sine of a small reduced phase
    ``w - k*pi/2``, with ``k`` odd for ``J_nu`` and even for ``Y_nu``, so its relative error is that of the reduced
    phase:

    - the reduced phase is formed in double-double from ``x``, the multiple of ``pi`` and the leading term
      ``q1 = (4*nu^2 - 1)/(8*x)`` of ``phi``;
    - the rest of ``phi`` is ``(atan(t) - t) + (Q - q1*P)/P``, with ``t = Q/P``, a sum whose 2 parts do not cancel. The
      rest of ``phi`` is computed in float64, and again in double-double where its rounding error would exceed a quarter
      of the reduced phase.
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
    # --- the reduced phase, in double-double ----
    w_approximation = x - (0.5 * nu + 0.25) * DD_PI.hi + q1.hi + phase_rest.hi
    k = math.floor(w_approximation / (0.5 * DD_PI.hi) + 0.5)
    multiple_of_pi = dd_add(dd_mul_float(DD_PI, 0.5 * nu), dd_mul_float(DD_PI, (2.0 * k + 1.0) * 0.25))
    x_minus_multiple_plus_q1 = dd_add(dd_sub(DoubleDouble(x, 0.0), multiple_of_pi), q1)
    reduced_phase = dd_add(x_minus_multiple_plus_q1, phase_rest)
    if phase_rest_size > 0.25 * abs(reduced_phase.hi):
        # next to a zero, the float64 rounding of the rest of phi would dominate the error of the reduced phase
        phase_rest = _hankel_phase_rest_in_double_double(nu, x, q1)
        reduced_phase = dd_add(x_minus_multiple_plus_q1, phase_rest)
    sine = math.sin(reduced_phase.hi)
    cosine = math.cos(reduced_phase.hi)
    sine_of_reduced_phase = sine + reduced_phase.lo * cosine
    cosine_of_reduced_phase = cosine - reduced_phase.lo * sine
    # --- cos(w) or sin(w), from the reduced phase
    if is_second_kind:
        # the branches below give cos(w); as sin(w) = cos(w - pi/2) and k counts multiples of pi/2, they give sin(w) for
        # k - 1
        k -= 1.0
    quarter_turns = int(k - 4.0 * math.floor(k / 4.0))
    if quarter_turns == 0:
        cosine_or_sine_of_w = cosine_of_reduced_phase
    elif quarter_turns == 1:
        cosine_or_sine_of_w = -sine_of_reduced_phase
    elif quarter_turns == 2:
        cosine_or_sine_of_w = -cosine_of_reduced_phase
    else:
        cosine_or_sine_of_w = sine_of_reduced_phase
    return modulus * cosine_or_sine_of_w


@numba.njit
def _hankel_series_rest(nu: float, x: float) -> tuple[float, float]:
    """Return ``P - 1`` and ``Q - q1`` of Hankel's expansion (DLMF 10.17.3), for ``x >= hankel_min_x(nu)``.

    ``q1 = (4*nu^2 - 1)/(8*x)`` is the first term of ``Q``, which the caller carries in double-double.

    The series diverge; the loop stops at the first term below 1e-32 or at their smallest term, whichever comes first.
    The error of the sum, about that smallest term, is an error of the phase, and for ``x >= 28`` it is below 1e-24.

    The function ports Boost.Math's function ``hankel_PQ`` of ``bessel_jy.hpp``, with the first term of ``Q`` left out.
    """
    mu = 4.0 * nu * nu
    eight_x = 8.0 * x
    term = (mu - 1.0) / eight_x
    p_rest = 0.0
    q_rest = 0.0
    k = 2.0
    odd_integer = 3.0
    i = 0
    while True:
        multiplier = (odd_integer * odd_integer - mu) / (k * eight_x)
        if i % 2 == 1:
            multiplier = -multiplier
        if odd_integer * odd_integer > mu and abs(multiplier) >= 1.0:
            return p_rest, q_rest
        term *= multiplier
        if i % 2 == 0:
            p_rest += term
        else:
            q_rest += term
        if abs(term) < 1e-32:
            return p_rest, q_rest
        k += 1.0
        odd_integer += 2.0
        i += 1


# This function repeats the recurrence of `_hankel_series_rest` in double-double. The float64 copy keeps `bessel_jv` and
# `bessel_yv` fast, and this copy runs only next to a zero, where the float64 rounding of the phase would dominate the
# error of the result.
@numba.njit
def _hankel_phase_rest_in_double_double(nu: float, x: float, q1: DoubleDouble) -> DoubleDouble:
    """Return ``phi - q1`` in double-double, with ``phi = atan(Q/P)`` and ``q1 = (4*nu^2 - 1)/(8*x)``.

    The function sums ``P - 1`` and ``Q - q1`` in double-double, with the recurrence of `_hankel_series_rest`, and
    returns ``(Q_rest - q1*P_rest)/P + (atan(t) - t)``, with ``P_rest = P - 1``, ``Q_rest = Q - q1`` and ``t = Q/P``.
    """
    nu_squared = two_product(nu, nu)
    mu = DoubleDouble(4.0 * nu_squared.hi, 4.0 * nu_squared.lo)
    eight_x = 8.0 * x
    term = q1
    p_rest = DoubleDouble(0.0, 0.0)
    q_rest = DoubleDouble(0.0, 0.0)
    k = 2.0
    odd_integer = 3.0
    i = 0
    is_summed = False
    while not is_summed:
        numerator = dd_sub(DoubleDouble(odd_integer * odd_integer, 0.0), mu)
        if i % 2 == 1:
            numerator = DoubleDouble(-numerator.hi, -numerator.lo)
        multiplier = dd_div(numerator, two_product(k, eight_x))
        if odd_integer * odd_integer > mu.hi and abs(multiplier.hi) >= 1.0:
            is_summed = True
        else:
            term = dd_mul(term, multiplier)
            if i % 2 == 0:
                p_rest = dd_add(p_rest, term)
            else:
                q_rest = dd_add(q_rest, term)
            is_summed = abs(term.hi) < 1e-34
            k += 1.0
            odd_integer += 2.0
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

    The function halves the angle ``atan(t)`` with ``atan(t) - t = 2*(atan(t') - t') - t^3/d^2``, with ``t' = t/d`` and
    ``d = 1 + sqrt(1 + t^2)``, until ``|t| <= 1/4``, then sums the Taylor series (DLMF 4.24.3). The parts of each step
    have the same sign, so nothing cancels.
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
