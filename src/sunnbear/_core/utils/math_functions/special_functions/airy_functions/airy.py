"""This module holds the Airy functions ``Ai`` and ``Bi`` with their derivatives.

It also holds the difference of 2 values of each of these 4 functions, and ``Ai`` and ``Bi`` at ``r + offset`` without
rounding the sum to a float64.
"""

import math

import numba

from .large_arguments import airy_ai_on_tail, airy_bi_on_growth, airy_functions_on_waves
from .maclaurin_series import airy_functions_by_maclaurin_series
from .taylor_series import differences_by_taylor_series, is_within_taylor_series_range

# Every function of this package that evaluates Ai or Bi, or one of their derivatives, left of `LOWEST_AIRY_X` returns
# NaN. At this x, the phase of the waves changes by about 0.2 between 2 neighboring floats, and further left by more, so
# the floats no longer resolve the waves.
LOWEST_AIRY_X = -1e10
# The Maclaurin series gives the values between these limits; beyond them, `large_arguments` does.
_MACLAURIN_MIN_X = -11.5
_MACLAURIN_MAX_X_OF_AI = 8.0
_MACLAURIN_MAX_X_OF_BI = 10.5


# ==================================================================================================
#  Values and derivatives
# ==================================================================================================
@numba.njit
def airy_ai_and_derivative(x: float) -> tuple[float, float]:
    """Return the Airy function ``Ai(x)`` and its derivative; both are NaN below -1e10 and for NaN, and 0 above 110."""
    if not x >= LOWEST_AIRY_X:
        return math.nan, math.nan
    elif x < _MACLAURIN_MIN_X:
        ai, ai_derivative, _, _ = airy_functions_on_waves(x)
        return ai, ai_derivative
    elif x <= _MACLAURIN_MAX_X_OF_AI:
        ai, ai_derivative, _, _ = airy_functions_by_maclaurin_series(x)
        return ai.hi, ai_derivative.hi
    else:
        return airy_ai_on_tail(x)


@numba.njit
def airy_bi_and_derivative(x: float) -> tuple[float, float]:
    """Return the Airy function ``Bi(x)`` and its derivative; both are NaN below -1e10 and for NaN.

    Both are infinite above about 104.4, where they overflow float64.
    """
    if not x >= LOWEST_AIRY_X:
        return math.nan, math.nan
    elif x < _MACLAURIN_MIN_X:
        _, _, bi, bi_derivative = airy_functions_on_waves(x)
        return bi, bi_derivative
    elif x <= _MACLAURIN_MAX_X_OF_BI:
        _, _, bi, bi_derivative = airy_functions_by_maclaurin_series(x)
        return bi.hi, bi_derivative.hi
    else:
        return airy_bi_on_growth(x)


@numba.njit
def airy_ai(x: float) -> float:
    """Return the Airy function ``Ai(x)``; the value is NaN below -1e10 and for NaN, and 0 above 110."""
    return airy_ai_and_derivative(x)[0]


@numba.njit
def airy_bi(x: float) -> float:
    """Return the Airy function ``Bi(x)``; the value is NaN below -1e10 and for NaN, and infinite above about 104.4."""
    return airy_bi_and_derivative(x)[0]


# ==================================================================================================
#  Differences, and values of a sum
# ==================================================================================================
@numba.njit
def airy_ai_difference(x: float, r: float, offset: float) -> float:
    """Return ``Ai(x) - Ai(r)``, without cancellation next to ``x = r``; ``offset`` is ``x - r``."""
    return _differences_of_ai_and_derivative(x, r, offset)[0]


@numba.njit
def airy_ai_derivative_difference(x: float, r: float, offset: float) -> float:
    """Return ``Ai'(x) - Ai'(r)``, without cancellation next to ``x = r``; ``offset`` is ``x - r``."""
    return _differences_of_ai_and_derivative(x, r, offset)[1]


@numba.njit
def airy_bi_difference(x: float, r: float, offset: float) -> float:
    """Return ``Bi(x) - Bi(r)``, without cancellation next to ``x = r``; ``offset`` is ``x - r``."""
    return _differences_of_bi_and_derivative(x, r, offset)[0]


@numba.njit
def airy_bi_derivative_difference(x: float, r: float, offset: float) -> float:
    """Return ``Bi'(x) - Bi'(r)``, without cancellation next to ``x = r``; ``offset`` is ``x - r``."""
    return _differences_of_bi_and_derivative(x, r, offset)[1]


@numba.njit
def airy_ai_of_sum(offset: float, r: float) -> float:
    """Return ``Ai(r + offset)``, without rounding ``r + offset`` to a float64 next to ``r``.

    With ``r`` the float64 nearest to a zero of ``Ai``, the result keeps its relative accuracy also where ``r + offset``
    lies closer to the zero than the spacing of the floats there.
    """
    if is_within_taylor_series_range(offset, r):
        ai_at_r, derivative_at_r = airy_ai_and_derivative(r)
        return ai_at_r + differences_by_taylor_series(offset, r, ai_at_r, derivative_at_r, 0.0)[0]
    else:
        return airy_ai(r + offset)


@numba.njit
def airy_bi_of_sum(offset: float, r: float) -> float:
    """Return ``Bi(r + offset)``, without rounding ``r + offset`` to a float64 next to ``r``.

    With ``r`` the float64 nearest to a zero of ``Bi``, the result keeps its relative accuracy also where ``r + offset``
    lies closer to the zero than the spacing of the floats there.
    """
    if is_within_taylor_series_range(offset, r):
        bi_at_r, derivative_at_r = airy_bi_and_derivative(r)
        return bi_at_r + differences_by_taylor_series(offset, r, bi_at_r, derivative_at_r, 0.0)[0]
    else:
        return airy_bi(r + offset)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _differences_of_ai_and_derivative(x: float, r: float, offset: float) -> tuple[float, float]:
    """Return ``Ai(x) - Ai(r)`` and ``Ai'(x) - Ai'(r)``, with ``offset = x - r``."""
    ai_at_r, derivative_at_r = airy_ai_and_derivative(r)
    if is_within_taylor_series_range(offset, r):
        return differences_by_taylor_series(offset, r, ai_at_r, derivative_at_r, 0.0)
    else:
        ai, ai_derivative = airy_ai_and_derivative(x)
        return ai - ai_at_r, ai_derivative - derivative_at_r


@numba.njit
def _differences_of_bi_and_derivative(x: float, r: float, offset: float) -> tuple[float, float]:
    """Return ``Bi(x) - Bi(r)`` and ``Bi'(x) - Bi'(r)``, with ``offset = x - r``."""
    bi_at_r, derivative_at_r = airy_bi_and_derivative(r)
    if is_within_taylor_series_range(offset, r):
        return differences_by_taylor_series(offset, r, bi_at_r, derivative_at_r, 0.0)
    else:
        bi, bi_derivative = airy_bi_and_derivative(x)
        return bi - bi_at_r, bi_derivative - derivative_at_r
