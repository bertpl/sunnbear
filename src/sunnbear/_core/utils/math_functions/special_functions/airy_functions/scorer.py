"""This module holds the Scorer functions ``Gi`` and ``Hi`` with their derivatives, and the difference of 2 values."""

import math

import numba

from .airy import airy_bi_and_derivative
from .maclaurin_series import scorer_functions_and_derivatives_by_maclaurin_series
from .scorer_tail import (
    SCORER_TAIL_MIN_ABS_X,
    is_within_scorer_tail_difference_range,
    scorer_tail_and_derivative,
    scorer_tail_difference,
)
from .taylor_series import differences_by_taylor_series_or_subtraction


@numba.njit
def scorer_gi_and_derivative(x: float) -> tuple[float, float]:
    """Return the Scorer function ``Gi(x)`` and its derivative; both are NaN below -1e10 and for NaN."""
    if abs(x) <= SCORER_TAIL_MIN_ABS_X:
        gi, gi_derivative, _, _ = scorer_functions_and_derivatives_by_maclaurin_series(x)
        return gi, gi_derivative
    else:
        tail, tail_derivative = scorer_tail_and_derivative(x)
        if x < 0.0:
            # Gi = Bi - Hi (DLMF 9.12.11), and the tail is -Hi
            bi, bi_derivative = airy_bi_and_derivative(x)
            return bi + tail, bi_derivative + tail_derivative
        else:
            return tail, tail_derivative


@numba.njit
def scorer_hi_and_derivative(x: float) -> tuple[float, float]:
    """Return the Scorer function ``Hi(x)`` and its derivative; both are NaN for NaN.

    Both are infinite above about 104.4, where they overflow float64.
    """
    if abs(x) <= SCORER_TAIL_MIN_ABS_X:
        _, _, hi, hi_derivative = scorer_functions_and_derivatives_by_maclaurin_series(x)
        return hi, hi_derivative
    else:
        tail, tail_derivative = scorer_tail_and_derivative(x)
        if x < 0.0:
            return -tail, -tail_derivative
        else:
            # Hi = Bi - Gi (DLMF 9.12.11), and the tail is Gi
            bi, bi_derivative = airy_bi_and_derivative(x)
            return bi - tail, bi_derivative - tail_derivative


@numba.njit
def scorer_gi_difference(x: float, offset: float, r: float) -> float:
    """Return ``Gi(x) - Gi(r)``, without cancellation next to ``x = r``.

    ``offset`` is ``x - r``, computed more accurately than from the rounded ``x`` and ``r``, such as with
    `offset_from_root`: next to ``r``, the result depends on ``x`` only through ``offset``.

    The result is NaN where ``x`` or ``r`` is NaN or lies below -1e10.
    """
    if r > 0.0 and is_within_scorer_tail_difference_range(offset, r):
        return scorer_tail_difference(offset, r)
    else:
        return differences_by_taylor_series_or_subtraction(
            scorer_gi_and_derivative, x, offset, r, constant=-1.0 / math.pi
        )[0]


@numba.njit
def scorer_hi_difference(x: float, offset: float, r: float) -> float:
    """Return ``Hi(x) - Hi(r)``, without cancellation next to ``x = r``.

    ``offset`` is ``x - r``, computed more accurately than from the rounded ``x`` and ``r``, such as with
    `offset_from_root`: next to ``r``, the result depends on ``x`` only through ``offset``.

    The result is NaN where ``x`` or ``r`` is NaN.
    """
    if r < 0.0 and is_within_scorer_tail_difference_range(offset, r):
        return -scorer_tail_difference(offset, r)
    else:
        return differences_by_taylor_series_or_subtraction(
            scorer_hi_and_derivative, x, offset, r, constant=1.0 / math.pi
        )[0]
