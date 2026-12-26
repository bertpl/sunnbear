"""This module holds the difference of 2 values of a modified Bessel function, as a Taylor series about 1 of them.

The series serves both ``I_nu`` and ``K_nu``, because both solve the modified Bessel equation
``x^2*F'' + x*F' - (x^2 + nu^2)*F = 0`` (DLMF 10.25.1), which gives every coefficient from ``F(r)`` and ``F'(r)``.
"""

import math

import numba

# The coefficient of offset^k in the series grows about as r^-k, because the equation is singular at 0. At an offset of
# r/3, the terms shrink fast enough for about 40 of them to suffice.
_SERIES_MAX_RELATIVE_OFFSET = 1.0 / 3.0
# The series stops once its last `_SERIES_N_SMALL_TERMS` terms are each below `_SERIES_TOLERANCE` times the sum:
# each term depends on the 4 terms before it, so a single small term does not end the series.
_SERIES_N_SMALL_TERMS = 4
_SERIES_TOLERANCE = 2.0**-60


@numba.njit
def is_within_taylor_series_range(nu: float, offset: float, r: float) -> bool:
    """Return whether `difference_by_taylor_series` applies to ``F(r + offset) - F(r)``, for ``r > 0``.

    ``|F'(r)/F(r)|`` is about ``sqrt(1 + (nu/r)^2)`` for ``I_nu`` and ``K_nu``. Where ``|offset|`` exceeds the inverse
    of that ratio, ``F(r + offset)`` and ``F(r)`` differ so much that subtracting them loses no precision, while the
    terms of the series would cancel.
    """
    return abs(offset) <= _SERIES_MAX_RELATIVE_OFFSET * r and abs(offset) * math.hypot(1.0, nu / r) <= 1.0


@numba.njit
def difference_by_taylor_series(nu: float, offset: float, r: float, value_at_r: float, derivative_at_r: float) -> float:
    """Return ``F(r + offset) - F(r)`` for ``F = I_nu`` or ``F = K_nu``, with about the relative accuracy of ``F'(r)``.

    The result is the sum over ``k >= 1`` of ``t_k = a_k*offset^k``, with ``a_k`` the Taylor coefficients of ``F`` about
    ``r``. The modified Bessel equation, written for ``x = r + offset``, gives with ``w = offset/r``

        (k + 2)*(k + 1)*t_(k+2) = -(k + 1)*(2*k + 1)*w*t_(k+1) - (k^2 - nu^2 - r^2)*w^2*t_k
                                  + 2*w*offset^2*t_(k-1) + w^2*offset^2*t_(k-2)

    with ``t_(-1) = t_(-2) = 0``. The recurrence runs on the terms, because the coefficients alone overflow for a small
    ``r`` and a high order.

    Args:
        nu: The order of ``F``.
        offset: The offset from ``r``, for which `is_within_taylor_series_range` holds.
        r: The expansion point of the series, above 0.
        value_at_r: ``F(r)``.
        derivative_at_r: ``F'(r)``.
    """
    w = offset / r
    w_squared = w * w
    offset_squared = offset * offset
    nu_squared_plus_r_squared = nu * nu + r * r
    t_minus_2 = 0.0
    t_minus_1 = 0.0
    t_0 = value_at_r
    t_1 = derivative_at_r * offset
    total = t_1
    n_small_terms = 0
    k = 0
    while n_small_terms < _SERIES_N_SMALL_TERMS:
        # --- t_(k+2) from t_(k-2) to t_(k+1) ----
        t_2 = (
            -(k + 1) * (2 * k + 1) * w * t_1
            - (k * k - nu_squared_plus_r_squared) * w_squared * t_0
            + 2.0 * w * offset_squared * t_minus_1
            + w_squared * offset_squared * t_minus_2
        ) / ((k + 2) * (k + 1))
        total += t_2
        # the negated comparison also ends the loop at NaN
        if not abs(t_2) > _SERIES_TOLERANCE * abs(total):
            n_small_terms += 1
        else:
            n_small_terms = 0
        t_minus_2, t_minus_1, t_0, t_1 = t_minus_1, t_0, t_1, t_2
        k += 1
    return total
