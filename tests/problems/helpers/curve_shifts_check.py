"""`follows_curve_shifts` checks, by evaluating a test problem's function, whether its curve moves by declared shifts.

With ``s_x`` and ``s_y`` the shifts per unit of ``c`` of a `CurveShiftsPerUnitOfC`, the check compares the 2 sides of
``f(x, c) = f(x - s_x*c, 0) + s_y*c`` at x-values across the test problem's interval, at several values of ``c`` on
each side of 0.

The values of ``c`` move the curve by a fraction of the interval's width along x, or, for a shift along y alone, by a
fraction of the range of ``f`` over the interval at ``c = 0``. A benchmark's c-range moves a curve by a similar amount.
The shift grows linearly with ``c``, so these values of ``c`` test the declared shifts as well as any others would,
with 1 exception: for a periodic function, a wrong shift passes the check where it moves the curve by a whole number of
periods at every value of ``c``. No 2 values of ``c`` are in a ratio of small whole numbers, so only a shift that is
wrong by many periods can do that.

The 2 sides need not agree to the last bit: the formula computes its shifted x in its own order of operations, which
can round differently from ``x - s_x*c``, as happens where a formula keeps full precision next to its root.

So, at each x-value, the check:

- evaluates the right side at ``x - s_x*c``, and accepts the x-value where the left side differs from the right side by
  at most the tolerance, which is the larger of `_RTOL` times the range of ``f(x, c)`` over the interval and
  `_MIN_TOLERANCE_ULPS` ulps of the largest ``|f(x, c)|`` over the interval;
- otherwise also evaluates the right side at the 2 neighbors of ``x - s_x*c``, the x-values `_X_NEIGHBOR_ULPS` ulps
  below and above it;
- then skips the x-value where the right side at ``x - s_x*c`` is non-finite but a neighbor's value is finite, or
  where the 3 values of the right side differ by more than the tolerance: a step or a pole of the function then lies
  within `_X_NEIGHBOR_ULPS` ulps of ``x - s_x*c``, so the left side and the right side can lie on opposite sides of the
  step or pole;
- rejects every other x-value.

For a function that is rough at the scale of float64 rounding, the 3 values of the right side differ by more than the
tolerance, so the check skips each x-value where the formula rounds the shifted x differently from ``x - s_x*c``.

The check judges a value of ``c`` only where it accepts at least `_MIN_ACCEPTED_X_VALUES` x-values; an x-value where
the left side is non-finite and at least 1 of the 3 values of the right side is non-finite is not rejected, but does not
count toward `_MIN_ACCEPTED_X_VALUES`.
"""

import math

import numpy as np

from sunnbear._core.problems.core import CandidateTestProblem
from sunnbear._core.problems.presentation import CurveShiftsPerUnitOfC

# _N_X_VALUES is the number of x-values, evenly spaced across the interval, bounds included.
_N_X_VALUES = 101
# _C_FRACTIONS are the distances by which the check's values of c move the curve, as fractions of the interval's width
# along x or of f's range along y; no 2 of them are in a ratio of small whole numbers.
_C_FRACTIONS = (-0.53, -0.23, 0.19, 0.61)
# _RTOL is the tolerance for the difference between the 2 sides, relative to the range of f(x, c) over the interval,
# unless _MIN_TOLERANCE_ULPS gives a larger tolerance; the plots on sunnbear's website need about 1e-3.
_RTOL = 1e-6
# _MIN_TOLERANCE_ULPS is the smallest tolerance, in float64 units of the largest |f(x, c)| over the interval.
#
# Where c moves a narrow bell out of a wide interval, or where f is nearly constant everywhere, _RTOL times the range of
# f is smaller than the rounding error of the 2 sides, which can be tens of units for a function with several steps of
# computation.
_MIN_TOLERANCE_ULPS = 256
# _X_NEIGHBOR_ULPS is the distance in float64 units, around the shifted x-value, over which the right side's range is
# taken.
_X_NEIGHBOR_ULPS = 64
# _MIN_ACCEPTED_X_VALUES is the smallest number of accepted x-values at which the check judges a value of c.
_MIN_ACCEPTED_X_VALUES = 10


def follows_curve_shifts(candidate: CandidateTestProblem, shifts: CurveShiftsPerUnitOfC) -> bool | None:
    """Return whether `candidate`'s curve moves by `shifts` per unit of ``c``, judged across its interval.

    Returns:
        True if the check rejects no x-value at any value of ``c`` that it judges; False if it rejects an x-value at a
        judged value of ``c``; None if the check judges no value of ``c``.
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
    """Return the values of ``c`` that move the curve by each fraction of `_C_FRACTIONS`.

    The result is empty where the shift, or for a shift along y alone the range of ``f`` over the interval, is 0.
    """
    if shifts.x_shift_per_unit_of_c != 0.0:
        c_at_fraction_1 = (candidate.b - candidate.a) / abs(shifts.x_shift_per_unit_of_c)
    elif shifts.y_shift_per_unit_of_c != 0.0:
        f_values = [value for value in _evaluate_f(candidate, x_values, 0.0) if math.isfinite(value)]
        if f_values:
            f_range = max(f_values) - min(f_values)
        else:
            f_range = 0.0
        c_at_fraction_1 = f_range / abs(shifts.y_shift_per_unit_of_c)
    else:
        c_at_fraction_1 = 0.0
    if c_at_fraction_1 > 0.0:
        return tuple(fraction * c_at_fraction_1 for fraction in _C_FRACTIONS)
    else:
        return ()


def _follows_curve_shifts_at_c(
    candidate: CandidateTestProblem, shifts: CurveShiftsPerUnitOfC, x_values: np.ndarray, c: float
) -> bool | None:
    """Return whether the check rejects no x-value at `c`, or None if it accepts too few x-values."""
    left_side_values = _evaluate_f(candidate, x_values, c)
    finite_left_side_values = left_side_values[np.isfinite(left_side_values)]
    if len(finite_left_side_values) == 0:
        return None
    else:
        f_range = float(np.max(finite_left_side_values) - np.min(finite_left_side_values))
        ulp_of_largest_abs_f = math.ulp(float(np.max(np.abs(finite_left_side_values))))
        tolerance = max(_RTOL * f_range, _MIN_TOLERANCE_ULPS * ulp_of_largest_abs_f)
        shifted_x_values = x_values - shifts.x_shift_per_unit_of_c * c
        y_shift = shifts.y_shift_per_unit_of_c * c
        right_side_values = _evaluate_f(candidate, shifted_x_values, 0.0) + y_shift
        n_accepted_x_values = 0
        for shifted_x, left_side_value, right_side_value in zip(
            shifted_x_values, left_side_values, right_side_values, strict=True
        ):
            if math.isfinite(left_side_value) and abs(left_side_value - right_side_value) <= tolerance:
                n_accepted_x_values += 1
                continue
            # the right side is evaluated at the neighbors only for an x-value that is not accepted yet, because the
            # neighbors do not affect whether an x-value is accepted
            neighbor_offset = _X_NEIGHBOR_ULPS * math.ulp(max(abs(shifted_x), abs(candidate.a), abs(candidate.b)))
            neighbor_x_values = np.array([shifted_x - neighbor_offset, shifted_x + neighbor_offset])
            right_side_values_nearby = np.append(
                _evaluate_f(candidate, neighbor_x_values, 0.0) + y_shift, right_side_value
            )
            finite_right_side_values_nearby = right_side_values_nearby[np.isfinite(right_side_values_nearby)]
            # a non-finite left side agrees where any of the 3 right-side values is non-finite; a finite left side
            # needs at least 1 finite right-side value
            if not math.isfinite(left_side_value):
                if len(finite_right_side_values_nearby) == len(right_side_values_nearby):
                    return False
            elif len(finite_right_side_values_nearby) == 0:
                return False
            elif (
                not math.isfinite(right_side_value)
                or np.max(finite_right_side_values_nearby) - np.min(finite_right_side_values_nearby) > tolerance
            ):
                # a step or a pole lies within _X_NEIGHBOR_ULPS ulps of the shifted x-value, so this x-value is skipped
                continue
            else:
                return False
        if n_accepted_x_values >= _MIN_ACCEPTED_X_VALUES:
            return True
        else:
            return None


def _evaluate_f(candidate: CandidateTestProblem, x_values: np.ndarray, c: float) -> np.ndarray:
    """Return ``f`` at `x_values` and `c`, with NaN where ``f`` raises an arithmetic or value error or is complex."""
    xc_fun = candidate.xc_fun
    values = []
    for x in x_values:
        try:
            value = xc_fun(float(x), c)
        except (ArithmeticError, ValueError):
            value = math.nan
        # with numba's compilation disabled, Python's ** gives a complex number where numba gives NaN, as for a
        # fractional power of a negative value
        if isinstance(value, complex):
            value = math.nan
        values.append(value)
    return np.array(values, dtype=float)
