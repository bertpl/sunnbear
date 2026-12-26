"""The check of the function values inside the interval rejects a candidate whose ``abs(f)`` exceeds the limit there.

The limit is `HIGHEST_ABS_FUNCTION_VALUE`. c-range calibration applies it at both bounds of the interval, and this check
applies it between them, at both ends of the c-range.

Where ``abs(f)`` can be larger inside the interval than at its bounds, the formula itself has to exclude the parameter
values for which ``abs(f)`` exceeds the limit. The check rejects a candidate whose formula fails to exclude them.

The check cannot find every value above the limit:

- a peak of ``abs(f)`` can be narrower than the steps of any grid, for example where f oscillates extremely fast or has
  a pole;
- to keep the check cheap, it evaluates f only at the 2 ends of the c-range, so it misses a value above the limit that
  occurs only at values of ``c`` between them.

At each end of the c-range, the check evaluates f on a grid of x-values, and then refines the grid where ``abs(f)`` is
highest:

1. The grid holds evenly spaced x-values. For each bound, it also holds x-values at 1/2, 1/4, 1/8, ... of the
   interval's width from that bound, because ``abs(f)`` often peaks so close to a bound that all evenly spaced x-values
   miss the peak.
2. Each refinement places evenly spaced x-values between the 2 neighbors of the x-value with the highest ``abs(f)``.
   The refinements find a peak that is narrower than the grid's steps, if ``abs(f)`` already rises toward the peak at
   the x-values around it.
"""

import numpy as np

from sunnbear._core.problems.core import TestProblem, XCFun

from .helpers import compute_function_value_if_within_limit

# The grid holds this many evenly spaced x-values, both bounds included. A lower number misses more peaks.
N_EVENLY_SPACED_X_VALUES = 129
# For each bound, the grid also holds this many x-values, at 1/2, 1/4, 1/8, ... of the interval's width from that bound.
# The closest one lies ``2^-N_X_VALUES_CLOSE_TO_EACH_BOUND`` times the interval's width away from the bound, and hardly
# any peak lies closer to a bound.
N_X_VALUES_CLOSE_TO_EACH_BOUND = 30
# The check refines the grid this many times. Each refinement divides the size of the steps by about
# ``(N_X_VALUES_PER_REFINEMENT - 1) / 2``.
N_REFINEMENTS_AROUND_HIGHEST_VALUE = 5
# Each refinement places this many x-values, the 2 neighbors included. The number is odd, so that the refined
# grid still contains the x-value with the highest ``abs(f)`` so far, as its middle x-value, when the 2 neighbors lie
# equally far from that x-value.
N_X_VALUES_PER_REFINEMENT = 9


def are_function_values_within_limit_inside_interval(problem: TestProblem) -> bool:
    """Return whether ``abs(f)`` is at most `HIGHEST_ABS_FUNCTION_VALUE` at every x-value that the check evaluates.

    The check evaluates f only at both ends of the calibrated test problem's c-range, and at a limited number of
    x-values, so True does not guarantee that ``abs(f)`` stays within the limit everywhere in the interval.

    The result is also False where f returns NaN or infinity, or raises.
    """
    xc_fun = problem.xc_fun
    grid_x_values = _build_grid_x_values(problem.a, problem.b)
    for c in (problem.c_range.c_min, problem.c_range.c_max):
        x_values = grid_x_values
        for _ in range(N_REFINEMENTS_AROUND_HIGHEST_VALUE):
            abs_values = _compute_abs_function_values_if_all_within_limit(xc_fun, x_values, c)
            if abs_values is None:
                return False
            # refine the grid between the 2 neighbors of the x-value with the highest abs(f)
            idx_highest = int(np.argmax(abs_values))
            x_values = np.linspace(
                x_values[max(idx_highest - 1, 0)],
                x_values[min(idx_highest + 1, len(x_values) - 1)],
                N_X_VALUES_PER_REFINEMENT,
            )
        # the loop does not evaluate the x-values of its last refinement
        if _compute_abs_function_values_if_all_within_limit(xc_fun, x_values, c) is None:
            return False
    return True


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _build_grid_x_values(a: float, b: float) -> np.ndarray:
    """Return the grid's distinct x-values in ``[a, b]``, in ascending order."""
    relative_distances_to_bound = 0.5 ** np.arange(1, N_X_VALUES_CLOSE_TO_EACH_BOUND + 1)
    fractions_of_width = np.concatenate(
        [
            np.linspace(0.0, 1.0, N_EVENLY_SPACED_X_VALUES),
            relative_distances_to_bound,
            1.0 - relative_distances_to_bound,
        ]
    )
    # rounding can put the last x-value just above b, where f may be undefined
    return np.minimum(a + np.unique(fractions_of_width) * (b - a), b)


def _compute_abs_function_values_if_all_within_limit(
    xc_fun: XCFun, x_values: np.ndarray, c: float
) -> list[float] | None:
    """Return ``abs(f(x, c))`` at each of `x_values`, or ``None`` when 1 of the values is not within the limit."""
    abs_values = []
    for x in x_values.tolist():
        value = compute_function_value_if_within_limit(xc_fun, x, c)
        if value is None:
            return None
        abs_values.append(abs(value))
    return abs_values
