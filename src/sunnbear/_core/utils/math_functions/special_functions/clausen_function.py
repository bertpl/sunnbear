"""This module holds the Clausen function ``Cl_s(x)``, the sum over ``k >= 1`` of ``sin(k*x)/k^s``.

``Cl_s`` is the imaginary part of the polylogarithm ``Li_s(exp(i*x))`` (DLMF 25.12.10). It has the period ``2*pi``, and
its zeros are the multiples of ``pi``. For a real ``x``, the integral of DLMF 25.12.11 gives::

    Cl_s(x) = sin(x)/(4*Gamma(s)) * integral over t > 0 of t^(s - 1)/(sinh(t/2)^2 + sin(x/2)^2)

The integrand is positive, so nothing cancels, and the factor ``sin(x)`` gives the function its relative accuracy next
to every zero. The module computes the offset of ``x`` from the nearest zero in double-double arithmetic, so that the
accuracy also holds for an ``x`` many periods away from 0.

The substitution ``t = exp(y)`` turns the integral into one over all real ``y``, for which the trapezoidal rule with a
fixed step converges exponentially fast.

Source: the formulas of the NIST Digital Library of Mathematical Functions (DLMF, https://dlmf.nist.gov/25.12).
"""

import math

import numba

from sunnbear._core.utils.double_double import DD_PI

from .gamma import gamma_function
from .nearest_multiple import nearest_multiple_index_and_offset

# The function's accuracy is verified for orders from `_LOWEST_ORDER` to `_HIGHEST_ORDER`, and for ``|x|`` up to
# `_HIGHEST_ABS_X`.
_LOWEST_ORDER = 1.0
_HIGHEST_ORDER = 4.0
_HIGHEST_ABS_X = 1e12
# The integrand is analytic for ``|Im(y)| < pi/2``, so the error of the trapezoidal rule falls as ``exp(-pi^2/step)``.
# This step keeps the relative error of the rule below 1e-16 for the orders from `_LOWEST_ORDER` to `_HIGHEST_ORDER`;
# the rounding errors of the loop add up to about 1e-14.
_STEP_OF_Y = 0.2
# Below ``t = 2*|sin(x/2)|``, the integrand over ``y`` falls as ``t^s``. The rule starts where ``t^s`` is
# ``exp(-_N_E_FOLDS)`` times its value at that ``t``, and stops at ``t = _HIGHEST_T``, beyond which the integrand is
# below ``1e-19`` of its largest value.
_N_E_FOLDS = 40.0
_HIGHEST_T = 60.0
# The rule never starts where ``t^s`` is below `_LOWEST_T_TO_THE_S`, so that ``t^s`` does not underflow.
_LOWEST_T_TO_THE_S = 1e-300
# The integral is computed with ``|sin(x/2)|`` raised to at least this value, because the square of a much smaller value
# would underflow. Only the sign of the function is right there.
_LOWEST_ABS_SINE_OF_HALF_X = 1e-150


@numba.njit
def clausen_function(x: float, s: float) -> float:
    """Return ``Cl_s(x)`` for a real order ``s`` from 1 to 4, to a relative accuracy of 1e-13, also next to its zeros.

    At ``s = 1``, the function is the sawtooth ``(pi - x)/2`` on ``(0, 2*pi)``. For an ``x`` within 1e-140 of an even
    multiple of ``pi``, only the sign of the result is right. The function takes about 1 microsecond per value.

    The function returns NaN:

    - for an order outside ``[1, 4]``, and for ``|x|`` above 1e12, where its accuracy is not verified;
    - when an argument is NaN.
    """
    if not (_LOWEST_ORDER <= s <= _HIGHEST_ORDER and abs(x) <= _HIGHEST_ABS_X):
        return math.nan
    n_half_periods, offset_from_zero = nearest_multiple_index_and_offset(x, DD_PI)
    offset = offset_from_zero.hi
    # x is n_half_periods*pi + offset, so for an odd n_half_periods, sin(x) is -sin(offset) and |sin(x/2)| is
    # cos(offset/2); both are computed from the offset, because x itself is rounded too coarsely next to a zero
    is_n_half_periods_odd = n_half_periods % 2.0 == 1.0
    if is_n_half_periods_odd:
        sine_of_x = -math.sin(offset)
        abs_sine_of_half_x = math.cos(0.5 * offset)
    else:
        sine_of_x = math.sin(offset)
        abs_sine_of_half_x = abs(math.sin(0.5 * offset))
    return 0.25 * sine_of_x * _integral_in_clausen_function(s, abs_sine_of_half_x) / gamma_function(s)


# ==================================================================================================
#  Helpers
# ==================================================================================================
@numba.njit
def _integral_in_clausen_function(s: float, w: float) -> float:
    """Return the integral over ``t > 0`` of ``t^(s - 1)/(sinh(t/2)^2 + w^2)``, where ``w`` is ``|sin(x/2)|``."""
    w = max(w, _LOWEST_ABS_SINE_OF_HALF_X)
    # for ``t < 2*w``, the integrand over ``y = log(t)`` falls as ``t^s`` toward ``t = 0``, so the sum starts where
    # ``t^s`` is negligible
    t = max(2.0 * w * math.exp(-_N_E_FOLDS / s), math.pow(_LOWEST_T_TO_THE_S, 1.0 / s))
    t_to_the_s = math.pow(t, s)
    ratio_of_successive_t = math.exp(_STEP_OF_Y)
    ratio_of_successive_t_to_the_s = math.exp(s * _STEP_OF_Y)
    total = 0.0
    # equal steps in ``y`` multiply ``t`` by a constant factor; the integrand over ``y`` is ``t^s/(sinh(t/2)^2 + w^2)``
    while t < _HIGHEST_T:
        total += t_to_the_s / (math.sinh(0.5 * t) ** 2 + w * w)
        t *= ratio_of_successive_t
        t_to_the_s *= ratio_of_successive_t_to_the_s
    return _STEP_OF_Y * total
