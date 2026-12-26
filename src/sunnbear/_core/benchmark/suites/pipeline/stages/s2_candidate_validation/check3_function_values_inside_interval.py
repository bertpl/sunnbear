"""The check of the function values inside the interval rejects a candidate whose ``abs(f)`` exceeds the limit there.

The limit is `HIGHEST_ABS_FUNCTION_VALUE`. c-range calibration applies it at both bounds of the interval, and this check
applies it between them, at both ends of the c-range.

A formula whose ``abs(f)`` can be larger inside the interval than at its bounds limits its own parameters. The check
finds a formula that does not. It cannot find every high value, because the peak of ``abs(f)`` can be narrower than any
grid's steps, for example where f oscillates extremely fast or has a pole.

At each end of the c-range, the check evaluates f on a grid of x-values, and then refines the grid where ``abs(f)`` is
highest:

1. The grid holds evenly spaced x-values, and x-values close to each bound, whose distance to the bound halves from each
   one to the next. ``abs(f)`` often peaks so close to a bound that all evenly spaced x-values miss the peak.
2. Each refinement places evenly spaced x-values between the 2 neighbors of the x-value with the highest ``abs(f)``.
   This finds a peak that is narrower than the grid's steps, if ``abs(f)`` already rises toward it at the x-values
   around it.
"""

import numpy as np

from sunnbear._core.problems.core import TestProblem, XCFun

from .helpers import value_within_limit

# The grid holds this many evenly spaced x-values, both bounds included. Half as many miss clearly more
# peaks.
N_EVENLY_SPACED_X_VALUES = 129
# The grid holds this many x-values close to each bound, at 1/2, 1/4, 1/8, ... of the interval's width from it. The last
# one lies at about 1e-9 of the width, and hardly any peak lies closer to a bound.
N_X_VALUES_CLOSE_TO_EACH_BOUND = 30
# The check refines the grid this many times. Each refinement makes the steps about 4 times as small, so all of them
# together make the steps about 1000 times as small.
N_REFINEMENTS_AROUND_HIGHEST_VALUE = 5
# Each refinement places this many x-values, the 2 neighbors included. An odd number keeps the x-value with the highest
# ``abs(f)`` among them where the grid is evenly spaced.
N_X_VALUES_PER_REFINEMENT = 9


def are_function_values_within_limit_inside_interval(problem: TestProblem) -> bool:
    """Return whether ``abs(f)`` of the calibrated test problem is within the limit at every x-value of the check.

    A value of NaN or infinity is not within the limit, and neither is an x-value at which f raises.
    """
    xc_fun = problem.xc_fun
    grid_x_values = _build_grid_x_values(problem.a, problem.b)
    for c in (problem.c_range.c_min, problem.c_range.c_max):
        x_values = grid_x_values
        for _ in range(N_REFINEMENTS_AROUND_HIGHEST_VALUE):
            abs_values = _abs_values_within_limit(xc_fun, x_values, c)
            if abs_values is None:
                return False
            idx_highest = int(np.argmax(abs_values))
            x_values = np.linspace(
                x_values[max(idx_highest - 1, 0)],
                x_values[min(idx_highest + 1, len(x_values) - 1)],
                N_X_VALUES_PER_REFINEMENT,
            )
        if _abs_values_within_limit(xc_fun, x_values, c) is None:
            return False
    return True


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _build_grid_x_values(a: float, b: float) -> np.ndarray:
    """Return the grid's distinct x-values in ``[a, b]``, in ascending order."""
    distances_to_bound = 0.5 ** np.arange(1, N_X_VALUES_CLOSE_TO_EACH_BOUND + 1)
    fractions_of_width = np.concatenate(
        [np.linspace(0.0, 1.0, N_EVENLY_SPACED_X_VALUES), distances_to_bound, 1.0 - distances_to_bound]
    )
    # rounding can put the last x-value just above b, where f may be undefined
    return np.minimum(a + np.unique(fractions_of_width) * (b - a), b)


def _abs_values_within_limit(xc_fun: XCFun, x_values: np.ndarray, c: float) -> list[float] | None:
    """Return ``abs(f(x, c))`` at each of `x_values`, or ``None`` when 1 of the values is not within the limit."""
    abs_values = []
    for x in x_values.tolist():
        value = value_within_limit(xc_fun, x, c)
        if value is None:
            return None
        abs_values.append(abs(value))
    return abs_values
