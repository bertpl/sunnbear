"""This module holds the exponential integral ``E_n`` of an integer order, and the difference of 2 of its values.

``E_n(x)`` is the integral of ``exp(-x*t)/t^n`` over ``t`` from 1 to infinity (DLMF 8.19.3). For ``x > 0``, it is
positive and decreasing, and approaches 0 as ``exp(-x)/x`` for a large ``x``. Next to 0:

- ``E_0(x) = exp(-x)/x`` has a pole;
- ``E_1`` has a logarithmic singularity;
- from ``n = 2`` on, ``E_n(0)`` is ``1/(n - 1)``. The slope of ``E_2`` is infinite there.

`exponential_integral_e_n` computes ``E_n(x)`` in 1 of these ways, depending on ``n`` and ``x``:

- **for n = 0,** the closed form;
- **for n = 1,** `exponential_integral_e1`;
- **from n = 2 on, next to 0:** ``E_n(0)`` plus the power series of ``E_n(x) - E_n(0)`` (DLMF 8.19.8);
- **from n = 2 on, elsewhere:** the continued fraction (DLMF 8.19.17), as Boost.Math evaluates it.

`exponential_integral_e_n_difference` computes ``E_n(y) - E_n(r)`` without cancellation next to ``y = r``:

- where ``y`` and ``r`` are at most 1, it sums the differences of the terms of the power series;
- where ``|y - r|`` is below ``r/8`` and at most 1, it sums the Taylor series about ``r``, whose coefficients are values
  of the exponential integrals of lower orders;
- elsewhere, it subtracts the 2 values of ``E_n``, which differ by enough that their difference does not cancel.

Sources: Boost.Math's ``expint.hpp``, for its continued fraction and for the limit of ``x`` below which the power series
replaces that fraction; the formulas of the NIST Digital Library of Mathematical Functions (DLMF,
https://dlmf.nist.gov/8.19).
"""

# `_e_n_by_continued_fraction`, and the condition on x in `exponential_integral_e_n` that picks it, are ported from C++
# code under the Boost Software License 1.0, (C) Copyright John Maddock 2007 and Matt Borland 2024;
# THIRD_PARTY_NOTICES.md holds that code's copyright and license notice.

import math

import numba

from sunnbear._core.utils.floats import FLOAT64_EPS

from .exponential_integral import exponential_integral_e1

_MINUS_EULER_GAMMA = -0.5772156649015329
# Each series stops once a term falls below `_SERIES_TOLERANCE` times the sum.
_SERIES_TOLERANCE = 2.0**-60
# Above `_UNDERFLOW_X`, E_n(x) underflows float64 for every order n >= 0.
_UNDERFLOW_X = 746.0
# `_TAYLOR_SERIES_MAX_RELATIVE_OFFSET` is the largest |offset|/r for which the Taylor series about r is summed.
_TAYLOR_SERIES_MAX_RELATIVE_OFFSET = 0.125
# `_POWER_SERIES_DIFFERENCE_MAX_X` is the largest y and r for which the differences of the power series' terms are
# summed.
_POWER_SERIES_DIFFERENCE_MAX_X = 1.0


@numba.njit
def exponential_integral_e_n(n: int, x: float) -> float:
    """Return ``E_n(x)`` for ``n >= 0``, within 8 ulps; NaN for ``x < 0`` and for NaN.

    For ``n = 0`` and ``n = 1``, the result is infinite at ``x = 0``. For ``x`` above about 740, the result is 0,
    because ``E_n(x)`` underflows float64 there.

    The accuracy is verified for ``n`` up to 32.
    """
    if not x >= 0.0:
        return math.nan
    elif x > _UNDERFLOW_X:
        return 0.0
    elif x == 0.0 and n <= 1:
        return math.inf
    elif n == 0:
        return _times_exp_of_minus_x(1.0 / x, x)
    elif n == 1:
        return exponential_integral_e1(x)
    elif x < 0.5 or x < (n - 2.0) / (n - 1.0):
        return 1.0 / (n - 1.0) + _e_n_difference_by_power_series(n, x, x, 0.0)
    else:
        return _e_n_by_continued_fraction(n, x)


@numba.njit
def exponential_integral_e_n_difference(n: int, y: float, offset: float, r: float) -> float:
    """Return ``E_n(y) - E_n(r)`` for ``n >= 1``, ``y >= 0`` and ``r > 0``, with full precision next to ``y = r``.

    `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``.

    The relative error is below 1e-14 for a result that is not subnormal, verified for ``n`` up to 32 and ``r`` up to
    690. The result is infinite for ``n = 1`` and ``y = 0``, and NaN for a negative ``y``.
    """
    if 0.0 <= y <= _POWER_SERIES_DIFFERENCE_MAX_X and r <= _POWER_SERIES_DIFFERENCE_MAX_X:
        return _e_n_difference_by_power_series(n, y, offset, r)
    elif abs(offset) < _TAYLOR_SERIES_MAX_RELATIVE_OFFSET * r and abs(offset) <= 1.0:
        return _e_n_difference_by_taylor_series(n, offset, r)
    else:
        return exponential_integral_e_n(n, y) - exponential_integral_e_n(n, r)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _e_n_difference_by_power_series(n: int, y: float, offset: float, r: float) -> float:
    """Return ``E_n(y) - E_n(r)`` for ``n >= 1`` and ``y`` and ``r`` from 0 to 1, by the power series (DLMF 8.19.8).

    ``offset`` is ``y - r``. With ``psi`` the digamma function and ``L(x) = psi(n) - ln(x)``, the series of ``E_n(x)``
    has the terms:

    - ``-(-x)^k/(k!*(1 - n + k))`` for each ``k`` from 0 on, except for ``k = n - 1``;
    - ``(-x)^(n - 1)/(n - 1)!*L(x)`` for ``k = n - 1``.

    The loop subtracts the 2 series term by term. It computes ``y^k - r^k`` as
    ``y*(y^(k - 1) - r^(k - 1)) + r^(k - 1)*(y - r)``, which does not cancel. The difference of the terms for ``k = 0``
    is 0, except for ``n = 1``.
    """
    psi_of_n = _MINUS_EULER_GAMMA
    for j in range(1, n):
        psi_of_n += 1.0 / j

    power_difference = 0.0  # y^k - r^k
    power_of_r = 1.0  # r^k
    signed_reciprocal_factorial = 1.0  # (-1)^k/k!
    total = 0.0
    term = 0.0
    k = 0
    # the size of a term ends the loop only after the term for k = n: for n >= 2, the term for k = 0 is 0, and the term
    # for k = n - 1, which holds the logarithm, can be larger than the terms before it
    while k <= n or abs(term) > _SERIES_TOLERANCE * abs(total):
        if k > 0:
            power_difference = y * power_difference + power_of_r * offset
            power_of_r *= r
            signed_reciprocal_factorial /= -k
        if k == n - 1:
            term = signed_reciprocal_factorial * _logarithmic_term_difference(
                n, y, offset, r, psi_of_n, power_difference, power_of_r
            )
        else:
            term = -signed_reciprocal_factorial * power_difference / (1.0 - n + k)
        total += term
        k += 1
    return total


@numba.njit
def _logarithmic_term_difference(
    n: int, y: float, offset: float, r: float, psi_of_n: float, power_difference: float, power_of_r: float
) -> float:
    """Return ``y^(n - 1)*L(y) - r^(n - 1)*L(r)``, with ``L(x) = psi(n) - ln(x)``.

    ``power_difference`` is ``y^(n - 1) - r^(n - 1)``, and ``power_of_r`` is ``r^(n - 1)``.

    Next to ``y = r``, the result is ``(y^(n - 1) - r^(n - 1))*L(y) - r^(n - 1)*ln(y/r)``, which does not cancel. For
    ``n = 1``, the result is infinite at ``y = 0``.
    """
    if y == 0.0 and n == 1:
        return math.inf
    elif offset < -0.5 * r or r == 0.0:
        # where y is far below r, offset/r is close to -1, and its rounding error would make log1p inaccurate, so the 2
        # terms are computed separately; for n >= 2, x^(n - 1)*L(x) goes to 0 at x = 0
        difference = 0.0
        if y > 0.0:
            difference += (power_difference + power_of_r) * (psi_of_n - math.log(y))
        if r > 0.0:
            difference -= power_of_r * (psi_of_n - math.log(r))
        return difference
    else:
        return power_difference * (psi_of_n - math.log(y)) - power_of_r * math.log1p(offset / r)


@numba.njit
def _e_n_difference_by_taylor_series(n: int, offset: float, r: float) -> float:
    """Return ``E_n(r + offset) - E_n(r)`` for ``n >= 1``, as the Taylor series about ``r``.

    ``|offset|`` is below `_TAYLOR_SERIES_MAX_RELATIVE_OFFSET` times ``r``, and at most 1.

    The kth derivative of ``E_n`` is ``(-1)^k*E_(n - k)`` (DLMF 8.19.13), and ``E_(m - 1)(r) = (exp(-r) -
    (m - 1)*E_m(r))/r`` gives the value at the next lower order (DLMF 8.19.12), also where that order is negative.
    """
    exp_of_minus_r = math.exp(-r)
    order = n - 1
    value_at_r = exponential_integral_e_n(order, r)
    power_over_factorial = -offset  # (-offset)^k/k!
    term = value_at_r * power_over_factorial
    total = term
    k = 1
    while abs(term) > _SERIES_TOLERANCE * abs(total):
        value_at_r = (exp_of_minus_r - (order - 1) * value_at_r) / r
        order -= 1
        k += 1
        power_over_factorial *= -offset / k
        term = value_at_r * power_over_factorial
        total += term
    return total


@numba.njit
def _e_n_by_continued_fraction(n: int, x: float) -> float:
    """Return ``E_n(x)`` for ``n >= 2`` and ``x >= 1/2``, as ``exp(-x)`` over a continued fraction (DLMF 8.19.17).

    The denominator is ``b_0 + a_1/(b_1 + a_2/(b_2 + ...))``, with ``a_k = -k*(n + k - 1)`` and ``b_k = n + x + 2*k``.
    The evaluation is that of Boost.Math's function ``expint_as_fraction``.
    """
    # the modified Lentz method finds the number of terms that the fraction needs; none of its denominators is 0,
    # because each is at least n + x + k
    c = n + x
    d = 0.0
    n_terms = 0
    ratio = math.inf
    while abs(ratio - 1.0) > FLOAT64_EPS:
        n_terms += 1
        a_k = -n_terms * (n + n_terms - 1.0)
        b_k = n + x + 2.0 * n_terms
        d = 1.0 / (b_k + a_k * d)
        c = b_k + a_k / c
        ratio = c * d

    # evaluating twice as many terms, from the last one backward, adds less rounding error
    n_terms *= 2
    denominator = n + x + 2.0 * n_terms
    for k in range(n_terms, 0, -1):
        denominator = (n + x + 2.0 * (k - 1)) - k * (n + k - 1.0) / denominator
    return _times_exp_of_minus_x(1.0 / denominator, x)


@numba.njit
def _times_exp_of_minus_x(factor: float, x: float) -> float:
    """Return ``factor*exp(-x)``, with ``exp(-x)`` applied in 2 halves, so that a subnormal result keeps its bits."""
    exp_of_minus_half_x = math.exp(-0.5 * x)
    return (factor * exp_of_minus_half_x) * exp_of_minus_half_x
