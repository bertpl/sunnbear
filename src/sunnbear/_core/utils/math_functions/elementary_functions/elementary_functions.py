"""This module holds elementary functions that `math` lacks."""

import math
import sys

import numba


@numba.njit
def sign(value: float) -> float:
    """Return -1.0, 0.0 or 1.0 for a negative, zero or positive `value`, and NaN for NaN."""
    if value > 0.0:
        return 1.0
    elif value < 0.0:
        return -1.0
    elif value == 0.0:
        return 0.0
    else:
        return value


@numba.njit
def signed_power(x: float, p: float) -> float:
    """Return ``sign(x)*abs(x)^p``, a power that keeps the sign of `x`, also for a `p` that is not an integer.

    Return 0 at ``x = 0`` for every `p`, also where ``0^p`` is 1 or infinite.
    """
    if x == 0.0:
        return 0.0
    else:
        return math.copysign(abs(x) ** p, x)


@numba.njit
def split_power(x: float, p_neg: float, p_pos: float) -> float:
    """Return ``x^p_pos`` for a positive `x`, ``-abs(x)^p_neg`` for a negative `x`, and 0 at ``x = 0``."""
    if x > 0.0:
        return x**p_pos
    elif x == 0.0:
        return 0.0
    else:
        return -((-x) ** p_neg)


@numba.njit
def split_slope(x: float, slope_neg: float, slope_pos: float) -> float:
    """Return ``slope_pos*x`` for ``x >= 0`` and ``slope_neg*x`` otherwise: a line that bends at 0."""
    if x >= 0.0:
        return slope_pos * x
    else:
        return slope_neg * x


# Below this x, 1/x exceeds 10^300, and `topologists_sine` returns -1, because at subnormal x, 1/x overflows to infinity
# and ``sin(inf)`` is NaN; the round value 1e-300 keeps a margin above that range.
_LOWEST_X_OF_TOPOLOGISTS_SINE = 1e-300


@numba.njit
def topologists_sine(x: float, phase: float) -> float:
    """Return ``sin(1/x - phase)`` for ``x >= 1e-300``, and -1 elsewhere, which includes every ``x <= 0``.

    The roots of ``sin(1/x - phase)`` accumulate at ``x = 0``. The value -1 at and below 0 lets a caller pass any float.
    """
    if x < _LOWEST_X_OF_TOPOLOGISTS_SINE:
        return -1.0
    else:
        return math.sin(1.0 / x - phase)


@numba.njit
def topologists_sine_maximum_x(k: float) -> float:
    """Return ``1/((2k - 3/2)*pi)``, the x-value of the `k`-th maximum of ``topologists_sine(x, 0)`` from the right.

    `k` is a whole number of at least 1; at ``k = 1``, the result is ``2/pi``, the largest x-value at which the sine
    is 1.
    """
    return 1.0 / ((2.0 * k - 1.5) * math.pi)


# `TINY_LINEAR_TERM_SLOPE` is 2^-918, about 4.5e-277: the slope of `tiny_linear_term`, the term that a test problem adds
# to a function that float64 makes exactly 0 on a band around its root.
TINY_LINEAR_TERM_SLOPE = sys.float_info.min / sys.float_info.epsilon**2

# `HIGHEST_ABS_FUNCTION_VALUE` is 10^150, the highest ``abs(f)`` of a test problem. The limit is a safety net against
# test problems where ``f`` overflows somewhere in the interval. It lies far below the largest float64 value, because
# the checks evaluate ``f`` only at a limited number of x-values, and a steep ``f`` can be much larger between them. It
# isn't there to protect solvers.
#
# The search for a test problem's c-range applies the limit at both bounds of the interval. A formula applies the limit
# itself where a range of its parameters would exceed it, and where ``abs(f)`` can be larger inside the interval than at
# its bounds. Candidate validation also checks the limit inside the interval, but can miss a narrow peak.
HIGHEST_ABS_FUNCTION_VALUE = 10.0**150

# `LOWEST_ABS_VALUE_AWAY_FROM_ROOTS` is 2^-1000, about 10^-301. A formula keeps ``abs(f)`` at or above it on a wide
# stretch of x-values away from the roots, such as a flat tail, where ``f`` would otherwise underflow to exactly 0.
#
# The limit is a round value with some margin above the subnormal values, which lie below 2^-1022.
#
# Some formulas subtract a constant, the level, from a function that falls to 0 on such a stretch. ``f`` then approaches
# minus the level there, so the formula applies the limit to the level.
#
# This limit does not apply next to an isolated root: there, `tiny_linear_term` prevents a stretch of exact zeros.
LOWEST_ABS_VALUE_AWAY_FROM_ROOTS = 2.0**-1000


@numba.njit
def tiny_linear_term(offset: float) -> float:
    """Return ``TINY_LINEAR_TERM_SLOPE*offset``, a term that keeps a formula's value from being exactly 0 near a root.

    `offset` is the formula's x-value minus that root. The term changes a value ``f`` by more than the rounding error of
    ``f`` only where ``abs(f)`` is below ``TINY_LINEAR_TERM_SLOPE*abs(offset)*2^52``, so wherever the formula's other
    terms are not 0, the term is too small to matter.

    Because the slope is a power of 2, the term is exact wherever ``abs(offset)`` is at least 2^-104.
    """
    return TINY_LINEAR_TERM_SLOPE * offset


@numba.njit
def real_root(value: float, n: int) -> float:
    """Return the real `n`-th root of `value`, for an odd `n`: negative for a negative `value`.

    In numba, `value**(1/n)` is NaN for a negative `value`, and in plain Python it is complex. For a value of 0 or more,
    the result is `value**(1/n)` exactly, with the rounding of that power.
    """
    if value < 0.0:
        return -((-value) ** (1.0 / n))
    else:
        return value ** (1.0 / n)


# Below this |t|, `expm1_minus_argument` sums the Taylor series of e^t - 1 - t, whose terms up to the power
# `_HIGHEST_POWER_OF_SERIES` give full precision there.
_HIGHEST_ABS_T_OF_SERIES = 1.0
_HIGHEST_POWER_OF_SERIES = 20


@numba.njit
def expm1_minus_argument(t: float) -> float:
    """Return ``e^t - 1 - t`` with full precision, also next to ``t = 0``, where ``expm1(t) - t`` would cancel.

    Next to 0, ``e^t - 1 - t`` is the Taylor series ``t^2/2! + t^3/3! + ...``, evaluated by Horner's rule; elsewhere
    ``expm1(t) - t``, which then loses at most a few bits.
    """
    if abs(t) < _HIGHEST_ABS_T_OF_SERIES:
        s = 1.0
        for k in range(_HIGHEST_POWER_OF_SERIES, 2, -1):
            s = 1.0 + t * s / k
        return 0.5 * t * t * s
    else:
        return math.expm1(t) - t


# `log1p_minus_argument` is ported from C++ code under the BSD 3-Clause license, © 2024 SciPy; THIRD_PARTY_NOTICES.md
# holds that code's copyright and license notice.
# Below this |x|, `log1p_minus_argument` sums the Taylor series of log(1 + x) - x, up to the term that no longer changes
# the sum, and up to `_MAX_N_TERMS_OF_LOG1P_SERIES` terms at most.
_HIGHEST_ABS_X_OF_LOG1P_SERIES = 0.5
_MAX_N_TERMS_OF_LOG1P_SERIES = 500
_MACHEP = 2.0**-53


@numba.njit
def log1p_minus_argument(x: float) -> float:
    """Return ``log(1 + x) - x`` with full precision, also next to ``x = 0``, where ``log1p(x) - x`` would cancel.

    For ``|x| < 0.5`` the function sums the Taylor series ``-x^2/2 + x^3/3 - ...`` of ``log(1 + x) - x``; elsewhere it
    computes ``log1p(x) - x``, which then loses at most a few bits.
    """
    if abs(x) < _HIGHEST_ABS_X_OF_LOG1P_SERIES:
        xfac = x
        res = 0.0
        n = 2
        while True:
            xfac *= -x
            term = xfac / n
            res += term
            n += 1
            if abs(term) < _MACHEP * abs(res) or n >= _MAX_N_TERMS_OF_LOG1P_SERIES:
                break
        return res
    else:
        return math.log1p(x) - x


# Below this |x|, `argument_minus_sine` sums the Taylor series of x - sin(x), whose terms up to the power
# `_HIGHEST_POWER_OF_SINE_SERIES` give full precision there.
_HIGHEST_ABS_X_OF_SINE_SERIES = 1.0
_HIGHEST_POWER_OF_SINE_SERIES = 19


@numba.njit
def argument_minus_sine(x: float) -> float:
    """Return ``x - sin(x)`` with full precision, also next to ``x = 0``, where the 2 terms would cancel.

    Next to 0, ``x - sin(x)`` is the Taylor series ``x^3/3! - x^5/5! + ...``, evaluated by Horner's rule; elsewhere the
    function subtracts the 2 terms, and this subtraction loses at most a few bits.
    """
    if abs(x) < _HIGHEST_ABS_X_OF_SINE_SERIES:
        s = 1.0
        for k in range(_HIGHEST_POWER_OF_SINE_SERIES, 3, -2):
            s = 1.0 - x * x * s / (k * (k - 1))
        return x * x * x * s / 6.0
    else:
        return x - math.sin(x)


@numba.njit
def sech(x: float) -> float:
    """Return the hyperbolic secant ``1/cosh(x)``, also for an ``abs(x)`` so large that ``cosh(x)`` would overflow."""
    return 2.0 * math.exp(-abs(x)) / (1.0 + math.exp(-2.0 * abs(x)))


@numba.njit
def csch(x: float) -> float:
    """Return the hyperbolic cosecant ``1/sinh(x)``, also for an ``abs(x)`` so large that ``sinh(x)`` would overflow.

    `x` must not be 0, where the function has a pole.
    """
    return math.copysign(-2.0 * math.exp(-abs(x)) / math.expm1(-2.0 * abs(x)), x)


@numba.njit
def log_position_ratio(y: float, offset: float, r: float) -> float:
    """Return ``log(y/r)`` for 2 positive positions ``y`` and ``r`` on an axis, with full precision next to ``y = r``.

    `offset` is ``y - r``, which the caller computes with full precision next to ``y = r``. Within ``|offset| <= r/2``
    the function returns ``log1p(offset/r)``; further out, ``y`` and ``r`` differ by at least a factor 3/2, and
    ``log(y) - log(r)`` loses at most a few bits.
    """
    if abs(offset) <= 0.5 * r:
        return math.log1p(offset / r)
    else:
        return math.log(y) - math.log(r)


@numba.njit
def abs_value_difference(y: float, dy: float) -> float:
    """Return ``|y + dy| - |y|`` with a single rounding, so with full precision next to ``dy = 0``."""
    y_plus_dy = y + dy
    if y >= 0.0:
        if y_plus_dy >= 0.0:
            return dy
        else:
            return -(2.0 * y + dy)
    elif y_plus_dy <= 0.0:
        return -dy
    else:
        return 2.0 * y + dy


@numba.njit
def is_subtraction_free_of_cancellation(minuend: float, subtrahend: float) -> bool:
    """Return whether ``minuend - subtrahend`` loses at most 2 bits to cancellation.

    That holds if the 2 values differ by at least a quarter of the larger one. For 2 values of 0, the result is False,
    because both may have underflowed.
    """
    larger_magnitude = max(abs(minuend), abs(subtrahend))
    return larger_magnitude > 0.0 and abs(minuend - subtrahend) >= 0.25 * larger_magnitude
