"""`follows_curve_shifts` checks, by evaluating a test problem's function, whether its curve moves by declared shifts.

With ``s_x`` and ``s_y`` the shifts per unit of ``c`` of a `CurveShiftsPerUnitOfC`, the check compares the 2 sides of
``f(x, c) = f(x - s_x*c, 0) + s_y*c`` at x-values across the test problem's interval, at several values of ``c`` on
each side of 0. The values of ``c`` move the curve by a fraction of the interval's width along x, or, for a shift along
y alone, by a fraction of the range of ``f`` over the interval at ``c = 0``: a benchmark's c-range moves a curve by a
similar amount, and the form is linear in ``c``, so these values test it as any others would.

The 2 sides need not agree to the last bit: the formula computes its shifted x in its own order of operations, which
can round differently from ``x - s_x*c``, as it does where a formula keeps full precision next to its root. So the check
accepts an x-value where the left side lies within the range of the right side over x-values `_X_NEIGHBOR_ULPS` float64
units on either side of ``x - s_x*c``, widened by `_RTOL` times the range of ``f(x, c)`` over the interval. A step of
the function then cannot fail the check by the rounding of the x-value next to it.

The check judges a value of ``c`` only where at least `_MIN_FINITE_X_VALUES` x-values give finite values on both sides;
an x-value where both sides are non-finite agrees.
"""

import math

import numpy as np

from sunnbear._core.problems.core import CandidateTestProblem, CurveShiftsPerUnitOfC

# _N_X_VALUES is the number of x-values, evenly spaced across the interval, bounds included.
_N_X_VALUES = 101
# _C_FRACTIONS are the moves of the curve, as fractions of the interval's width along x or of f's range along y, at the
# values of c that the check compares at.
_C_FRACTIONS = (-0.6, -0.2, 0.2, 0.6)
# _RTOL is the largest difference between the 2 sides, relative to the range of f(x, c) over the interval, that still
# counts as agreement; the site's plots need about 1e-3.
_RTOL = 1e-6
# _X_NEIGHBOR_ULPS is the distance in float64 units, around the shifted x-value, over which the right side's range is
# taken.
_X_NEIGHBOR_ULPS = 64
# _MIN_FINITE_X_VALUES is the smallest number of x-values with finite values on both sides that judges a value of c.
_MIN_FINITE_X_VALUES = 10


def follows_curve_shifts(candidate: CandidateTestProblem, shifts: CurveShiftsPerUnitOfC) -> bool | None:
    """Return whether `candidate`'s curve moves by `shifts` per unit of ``c``, judged across its interval.

    Returns:
        True if the 2 sides agree at every x-value at every value of ``c`` that the check judges; False if they disagree
        at some x-value of a judged value of ``c``; None if the check judges no value of ``c``.
    """
    x_values = np.linspace(candidate.a, candidate.b, _N_X_VALUES)
    is_judged = False
    for c in _c_values(candidate, shifts, x_values):
        result = _follows_curve_shifts_at_c(candidate, shifts, x_values, c)
        if result is False:
            return False
        elif result is True:
            is_judged = True
    if is_judged:
        return True
    else:
        return None


def _c_values(
    candidate: CandidateTestProblem, shifts: CurveShiftsPerUnitOfC, x_values: np.ndarray
) -> tuple[float, ...]:
    """Return the values of ``c`` that move the curve by each fraction of `_C_FRACTIONS`, or none for a zero shift."""
    if shifts.x_shift_per_unit_of_c != 0.0:
        unit_of_move = (candidate.b - candidate.a) / abs(shifts.x_shift_per_unit_of_c)
    elif shifts.y_shift_per_unit_of_c != 0.0:
        f_values = [value for value in _evaluate(candidate, x_values, 0.0) if math.isfinite(value)]
        f_range = max(f_values) - min(f_values) if f_values else 0.0
        unit_of_move = f_range / abs(shifts.y_shift_per_unit_of_c)
    else:
        unit_of_move = 0.0
    if unit_of_move > 0.0:
        return tuple(fraction * unit_of_move for fraction in _C_FRACTIONS)
    else:
        return ()


def _follows_curve_shifts_at_c(
    candidate: CandidateTestProblem, shifts: CurveShiftsPerUnitOfC, x_values: np.ndarray, c: float
) -> bool | None:
    """Return whether the 2 sides agree at every x-value at `c`, or None if too few x-values are finite on both."""
    left = _evaluate(candidate, x_values, c)
    finite_left = left[np.isfinite(left)]
    if len(finite_left) == 0:
        return None
    tolerance = _RTOL * max(
        float(np.max(finite_left) - np.min(finite_left)), math.ulp(float(np.max(np.abs(finite_left))))
    )
    n_finite_on_both_sides = 0
    for x, left_value in zip(x_values, left, strict=True):
        shifted_x = x - shifts.x_shift_per_unit_of_c * c
        step = _X_NEIGHBOR_ULPS * math.ulp(max(abs(shifted_x), abs(candidate.a), abs(candidate.b)))
        right = _evaluate(candidate, np.array([shifted_x - step, shifted_x, shifted_x + step]), 0.0)
        right = right + shifts.y_shift_per_unit_of_c * c
        finite_right = right[np.isfinite(right)]
        if not math.isfinite(left_value):
            if len(finite_right) == len(right):
                return False
        elif len(finite_right) == 0:
            return False
        else:
            n_finite_on_both_sides += 1
            if not np.min(finite_right) - tolerance <= left_value <= np.max(finite_right) + tolerance:
                return False
    if n_finite_on_both_sides >= _MIN_FINITE_X_VALUES:
        return True
    else:
        return None


def _evaluate(candidate: CandidateTestProblem, x_values: np.ndarray, c: float) -> np.ndarray:
    """Return ``f`` at `x_values` and `c`, with NaN where ``f`` raises an arithmetic or value error."""
    xc_fun = candidate.xc_fun
    values = []
    for x in x_values:
        try:
            values.append(xc_fun(float(x), c))
        except (ArithmeticError, ValueError):
            values.append(math.nan)
    return np.array(values, dtype=float)
