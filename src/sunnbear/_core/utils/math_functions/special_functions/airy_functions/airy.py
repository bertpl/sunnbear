"""This module holds the Airy functions ``Ai`` and ``Bi`` with their derivatives.

It also holds the difference of 2 values of each of these 4 functions, and ``Ai`` and ``Bi`` at ``r + offset`` without
rounding the sum to a float64.
"""

import math

import numba

from .large_arguments import (
    airy_ai_and_derivative_on_tail,
    airy_bi_and_derivative_on_growth,
    airy_functions_and_derivatives_on_waves,
)
from .maclaurin_series import airy_functions_and_derivatives_by_maclaurin_series
from .taylor_series import (
    differences_by_taylor_series,
    differences_by_taylor_series_or_subtraction,
    is_within_taylor_series_range,
)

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
        ai, ai_derivative, _, _ = airy_functions_and_derivatives_on_waves(x)
        return ai, ai_derivative
    elif x <= _MACLAURIN_MAX_X_OF_AI:
        ai, ai_derivative, _, _ = airy_functions_and_derivatives_by_maclaurin_series(x)
        return ai.hi, ai_derivative.hi
    else:
        return airy_ai_and_derivative_on_tail(x)


@numba.njit
def airy_bi_and_derivative(x: float) -> tuple[float, float]:
    """Return the Airy function ``Bi(x)`` and its derivative; both are NaN below -1e10 and for NaN.

    Both are infinite above about 104.4, where they overflow float64.
    """
    if not x >= LOWEST_AIRY_X:
        return math.nan, math.nan
    elif x < _MACLAURIN_MIN_X:
        _, _, bi, bi_derivative = airy_functions_and_derivatives_on_waves(x)
        return bi, bi_derivative
    elif x <= _MACLAURIN_MAX_X_OF_BI:
        _, _, bi, bi_derivative = airy_functions_and_derivatives_by_maclaurin_series(x)
        return bi.hi, bi_derivative.hi
    else:
        return airy_bi_and_derivative_on_growth(x)


# ==================================================================================================
#  Differences, and values of a sum
# ==================================================================================================
@numba.njit
def airy_ai_difference(x: float, offset: float, r: float) -> float:
    """Return ``Ai(x) - Ai(r)``, without cancellation next to ``x = r``.

    ``offset`` is ``x - r``, computed more accurately than from the rounded ``x`` and ``r``, such as with
    `offset_from_root`: next to ``r``, the result depends on ``x`` only through ``offset``.

    The result is NaN where ``x`` or ``r`` is NaN or lies below -1e10.
    """
    return differences_by_taylor_series_or_subtraction(airy_ai_and_derivative, x, offset, r, constant=0.0)[0]


@numba.njit
def airy_ai_derivative_difference(x: float, offset: float, r: float) -> float:
    """Return ``Ai'(x) - Ai'(r)``, without cancellation next to ``x = r``.

    ``offset`` is ``x - r``, computed more accurately than from the rounded ``x`` and ``r``, such as with
    `offset_from_root`: next to ``r``, the result depends on ``x`` only through ``offset``.

    The result is NaN where ``x`` or ``r`` is NaN or lies below -1e10.
    """
    return differences_by_taylor_series_or_subtraction(airy_ai_and_derivative, x, offset, r, constant=0.0)[1]


@numba.njit
def airy_bi_difference(x: float, offset: float, r: float) -> float:
    """Return ``Bi(x) - Bi(r)``, without cancellation next to ``x = r``.

    ``offset`` is ``x - r``, computed more accurately than from the rounded ``x`` and ``r``, such as with
    `offset_from_root`: next to ``r``, the result depends on ``x`` only through ``offset``.

    The result is NaN where ``x`` or ``r`` is NaN or lies below -1e10.
    """
    return differences_by_taylor_series_or_subtraction(airy_bi_and_derivative, x, offset, r, constant=0.0)[0]


@numba.njit
def airy_bi_derivative_difference(x: float, offset: float, r: float) -> float:
    """Return ``Bi'(x) - Bi'(r)``, without cancellation next to ``x = r``.

    ``offset`` is ``x - r``, computed more accurately than from the rounded ``x`` and ``r``, such as with
    `offset_from_root`: next to ``r``, the result depends on ``x`` only through ``offset``.

    The result is NaN where ``x`` or ``r`` is NaN or lies below -1e10.
    """
    return differences_by_taylor_series_or_subtraction(airy_bi_and_derivative, x, offset, r, constant=0.0)[1]


@numba.njit
def airy_ai_of_sum(offset: float, r: float) -> float:
    """Return ``Ai(r + offset)``, without rounding ``r + offset`` to a float64 next to ``r``.

    With ``r`` the float64 nearest to a zero of ``Ai``, the result keeps its relative accuracy also where ``r + offset``
    lies closer to the zero than the spacing of the floats there.

    The result is NaN where ``r + offset`` lies below -1e10, and where ``offset`` or ``r`` is NaN.
    """
    if is_within_taylor_series_range(offset, r):
        ai_at_r, derivative_at_r = airy_ai_and_derivative(r)
        return ai_at_r + differences_by_taylor_series(offset, r, ai_at_r, derivative_at_r, constant=0.0)[0]
    else:
        return airy_ai_and_derivative(r + offset)[0]


@numba.njit
def airy_bi_of_sum(offset: float, r: float) -> float:
    """Return ``Bi(r + offset)``, without rounding ``r + offset`` to a float64 next to ``r``.

    With ``r`` the float64 nearest to a zero of ``Bi``, the result keeps its relative accuracy also where ``r + offset``
    lies closer to the zero than the spacing of the floats there.

    The result is NaN where ``r + offset`` lies below -1e10, and where ``offset`` or ``r`` is NaN.
    """
    if is_within_taylor_series_range(offset, r):
        bi_at_r, derivative_at_r = airy_bi_and_derivative(r)
        return bi_at_r + differences_by_taylor_series(offset, r, bi_at_r, derivative_at_r, constant=0.0)[0]
    else:
        return airy_bi_and_derivative(r + offset)[0]
