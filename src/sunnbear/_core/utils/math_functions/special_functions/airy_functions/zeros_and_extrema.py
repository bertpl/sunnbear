"""This module finds the zeros of ``Ai``, ``Bi`` and their derivatives, and the extrema of ``Gi``.

The zeros of the derivatives are the extrema of ``Ai`` and ``Bi``. The zeros of ``Ai`` and ``Bi`` are also the extrema
of the derivatives, because ``y'' = x*y`` is 0 there.

Each function starts Newton's method at the leading terms of an asymptotic expansion. These terms lie within a few
percent of the exact zero or extremum, even for the first one.
"""

import math
from collections.abc import Callable

import numba

from .airy import airy_ai_and_derivative, airy_bi_and_derivative
from .scorer import scorer_gi_and_derivative

# Newton's method stops after a step below this fraction of x. At a large |x|, a step that changes the phase of the
# waves by p leaves a phase error of about p^3, so the last step leaves an error below the spacing of the floats.
_RELATIVE_STEP_TOLERANCE = 1e-12


@numba.njit
def airy_ai_zero(m: float) -> float:
    """Return the `m`-th zero of ``Ai``, counted from the right, for an integer ``m >= 1``.

    The result is NaN for a zero below -1e10.
    """
    # DLMF 9.9.6
    x = _approximate_airy_zero(0.375 * math.pi * (4.0 * m - 1.0))
    return _zero_by_newtons_method(airy_ai_and_derivative, x)


@numba.njit
def airy_bi_zero(m: float) -> float:
    """Return the `m`-th zero of ``Bi``, counted from the right, for an integer ``m >= 1``.

    The result is NaN for a zero below -1e10.
    """
    # DLMF 9.9.10
    x = _approximate_airy_zero(0.375 * math.pi * (4.0 * m - 3.0))
    return _zero_by_newtons_method(airy_bi_and_derivative, x)


@numba.njit
def airy_ai_derivative_zero(m: float) -> float:
    """Return the `m`-th zero of ``Ai'``, counted from the right, for an integer ``m >= 1``.

    It is the `m`-th extremum of ``Ai``, and the first one is the maximum right of all zeros of ``Ai``. The result is
    NaN for a zero below -1e10.
    """
    # DLMF 9.9.8
    x = _approximate_airy_derivative_zero(0.375 * math.pi * (4.0 * m - 3.0))
    return _zero_by_newtons_method(_first_and_second_derivative_of_ai, x)


@numba.njit
def airy_bi_derivative_zero(m: float) -> float:
    """Return the `m`-th zero of ``Bi'``, counted from the right, for an integer ``m >= 1``.

    It is the `m`-th extremum of ``Bi``, and the first one is the minimum between the first 2 zeros of ``Bi``. The
    result is NaN for a zero below -1e10.
    """
    # DLMF 9.9.12
    x = _approximate_airy_derivative_zero(0.375 * math.pi * (4.0 * m - 1.0))
    return _zero_by_newtons_method(_first_and_second_derivative_of_bi, x)


@numba.njit
def scorer_gi_extremum_left_of_maximum(m: float) -> float:
    """Return the `m`-th extremum of ``Gi`` left of its highest point, counted from the right, for ``m >= 1``.

    ``m`` is an integer. The result is NaN for an extremum below -1e10.

    The waves of ``Gi`` are those of ``Bi`` plus a slowly changing term, so the extremum lies close to the `m`-th zero
    of ``Bi'``.
    """
    # DLMF 9.9.12
    x = _approximate_airy_derivative_zero(0.375 * math.pi * (4.0 * m - 1.0))
    return _zero_by_newtons_method(_first_and_second_derivative_of_gi, x)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _approximate_airy_zero(t: float) -> float:
    """Return ``-t^(2/3)*(1 + 5/(48*t^2))``, the first 2 terms of the expansion of a zero in ``t`` (DLMF 9.9.18)."""
    return -math.pow(t, 2.0 / 3.0) * (1.0 + 5.0 / 48.0 / (t * t))


@numba.njit
def _approximate_airy_derivative_zero(t: float) -> float:
    """Return ``-t^(2/3)*(1 - 7/(48*t^2))``, the first 2 terms of the expansion of a zero in ``t`` (DLMF 9.9.19)."""
    return -math.pow(t, 2.0 / 3.0) * (1.0 - 7.0 / 48.0 / (t * t))


@numba.njit
def _first_and_second_derivative_of_ai(x: float) -> tuple[float, float]:
    """Return ``Ai'(x)`` and ``Ai''(x) = x*Ai(x)`` (DLMF 9.2.1)."""
    ai, ai_derivative = airy_ai_and_derivative(x)
    return ai_derivative, x * ai


@numba.njit
def _first_and_second_derivative_of_bi(x: float) -> tuple[float, float]:
    """Return ``Bi'(x)`` and ``Bi''(x) = x*Bi(x)`` (DLMF 9.2.1)."""
    bi, bi_derivative = airy_bi_and_derivative(x)
    return bi_derivative, x * bi


@numba.njit
def _first_and_second_derivative_of_gi(x: float) -> tuple[float, float]:
    """Return ``Gi'(x)`` and ``Gi''(x) = x*Gi(x) - 1/pi`` (DLMF 9.12.1)."""
    gi, gi_derivative = scorer_gi_and_derivative(x)
    return gi_derivative, x * gi - 1.0 / math.pi


@numba.njit
def _zero_by_newtons_method(function_and_derivative: Callable, x: float) -> float:
    """Return the zero that Newton's method reaches from the start ``x``, or NaN if the function becomes NaN."""
    while True:
        value, derivative = function_and_derivative(x)
        step = value / derivative
        x -= step
        # the negated comparison also ends the loop at NaN
        if not abs(step) > _RELATIVE_STEP_TOLERANCE * abs(x):
            return x
