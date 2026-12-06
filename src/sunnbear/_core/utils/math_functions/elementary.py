"""This module holds the sign, the real odd root and e^t - 1 - t, which `math` lacks."""

import math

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
def real_root(value: float, n: int) -> float:
    """Return the real `n`-th root of `value`, for an odd `n`: negative for a negative `value`.

    In numba, `value**(1/n)` is NaN for a negative `value`, and in plain Python it is complex. For a value of 0 or more,
    the result is `value**(1/n)` exactly, with the rounding of that power.
    """
    if value < 0.0:
        return -((-value) ** (1.0 / n))
    else:
        return value ** (1.0 / n)


# Below this |t|, `expm1_minus_argument` sums the Taylor series of e^t - 1 - t, whose terms from t^2/2 to t^20/20!
# give full precision there.
_HIGHEST_ABS_T_OF_SERIES = 1.0
_HIGHEST_POWER_OF_SERIES = 20


@numba.njit
def expm1_minus_argument(t: float) -> float:
    """Return ``e^t - 1 - t`` with full precision, also next to ``t = 0``, where ``expm1(t) - t`` would cancel.

    For ``|t| < 1`` it is the Taylor series ``t^2/2! + t^3/3! + ...`` up to ``t^20/20!``, evaluated by Horner's rule;
    elsewhere ``expm1(t) - t``, which then loses at most a few bits.
    """
    if abs(t) < _HIGHEST_ABS_T_OF_SERIES:
        s = 1.0
        for k in range(_HIGHEST_POWER_OF_SERIES, 2, -1):
            s = 1.0 + t * s / k
        return 0.5 * t * t * s
    else:
        return math.expm1(t) - t
