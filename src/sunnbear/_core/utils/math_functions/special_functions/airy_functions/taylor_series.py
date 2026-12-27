"""This module holds the difference of 2 values of an Airy or Scorer function, and its value at a sum, as Taylor series.

The series expands the function about ``r``, which is the x of one of the 2 values, or the first term of the sum
``r + offset``. It serves ``Ai``, ``Bi``, ``Gi`` and ``Hi``, because each solves ``y'' = x*y + ode_constant``. That
equation gives every coefficient from the function's value and derivative at ``r``.
"""

from collections.abc import Callable

import numba

# The series stops once its last `_N_SMALL_TERMS` terms are each below `_TOLERANCE` times the sum: each term depends on
# the 3 before it, so fewer small terms do not show that the sum has converged.
_N_SMALL_TERMS = 3
_TOLERANCE = 2.0**-60


@numba.njit
def differences_by_taylor_series_or_subtraction(
    function_and_derivative: Callable, x: float, offset: float, r: float, ode_constant: float
) -> tuple[float, float]:
    """Return ``y(x) - y(r)`` and ``y'(x) - y'(r)`` for a solution ``y`` of ``y'' = x*y + ode_constant``.

    ``offset`` is ``x - r``, computed more accurately than from the rounded ``x`` and ``r``: next to ``r``, the result
    depends on ``x`` only through ``offset``. `function_and_derivative` is a numba-compiled function that returns ``y``
    and ``y'``.
    """
    y_at_r, derivative_at_r = function_and_derivative(r)
    if _is_within_taylor_series_range(offset, r):
        return _differences_by_taylor_series(offset, r, y_at_r, derivative_at_r, ode_constant)
    else:
        y, derivative = function_and_derivative(x)
        return y - y_at_r, derivative - derivative_at_r


@numba.njit
def value_of_sum_by_taylor_series_or_directly(
    function_and_derivative: Callable, offset: float, r: float, ode_constant: float
) -> float:
    """Return ``y(r + offset)`` for a solution ``y`` of ``y'' = x*y + ode_constant``.

    Next to ``r``, the result does not depend on the rounding of ``r + offset`` to a float64. `function_and_derivative`
    is a numba-compiled function that returns ``y`` and ``y'``.
    """
    if _is_within_taylor_series_range(offset, r):
        y_at_r, derivative_at_r = function_and_derivative(r)
        return y_at_r + _differences_by_taylor_series(offset, r, y_at_r, derivative_at_r, ode_constant)[0]
    else:
        return function_and_derivative(r + offset)[0]


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _is_within_taylor_series_range(offset: float, r: float) -> bool:
    """Return whether `_differences_by_taylor_series` applies; False where ``r`` or ``offset`` is NaN.

    The exponent or phase of the Airy functions is about ``2/3*|x|^(3/2)``. The condition ``offset^2*(1 + |r|) <= 1``
    keeps the change of that exponent or phase from ``r`` to ``r + offset`` below about 1. The terms of the series then
    stay small, so that summing them loses little accuracy.
    """
    return offset * offset * (1.0 + abs(r)) <= 1.0


@numba.njit
def _differences_by_taylor_series(
    offset: float, r: float, y_at_r: float, derivative_at_r: float, ode_constant: float
) -> tuple[float, float]:
    """Return ``y(r + offset) - y(r)`` and ``y'(r + offset) - y'(r)`` for a solution of ``y'' = x*y + ode_constant``.

    The Taylor coefficients of ``y`` about ``r`` start with ``a_0 = y(r)`` and ``a_1 = y'(r)``. The differential
    equation then gives ``(k - 1)*k*a_k = r*a_(k-2) + a_(k-3)``, with ``a_(-1)`` equal to ``ode_constant``.

    Args:
        offset: The offset from ``r``, for which `_is_within_taylor_series_range` holds.
        r: The point of expansion of the series.
        y_at_r: ``y(r)``.
        derivative_at_r: ``y'(r)``.
        ode_constant: The constant term of the differential equation: 0 for ``Ai`` and ``Bi``, ``-1/pi`` for ``Gi``, and
            ``1/pi`` for ``Hi``.
    """
    a_minus_1, a_0, a_1 = ode_constant, y_at_r, derivative_at_r
    difference = a_1 * offset
    derivative_difference = 0.0
    power = 1.0  # offset^(k - 1)
    n_small_terms = 0
    k = 1
    while n_small_terms < _N_SMALL_TERMS:
        k += 1
        power *= offset
        # compute a_k from a_(k-2) and a_(k-3)
        a_2 = (r * a_0 + a_minus_1) / ((k - 1) * k)
        a_minus_1, a_0, a_1 = a_0, a_1, a_2
        term, derivative_term = a_2 * power * offset, k * a_2 * power
        difference += term
        derivative_difference += derivative_term
        # the comparisons are False for NaN, so that a NaN ends the loop
        if abs(term) > _TOLERANCE * abs(difference) or abs(derivative_term) > _TOLERANCE * abs(derivative_difference):
            n_small_terms = 0
        else:
            n_small_terms += 1
    return difference, derivative_difference
