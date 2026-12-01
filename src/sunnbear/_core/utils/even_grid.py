"""This module evaluates a function of x at evenly spaced x-values, with NaN where the function has no finite value."""

import math
from collections.abc import Callable

import numpy as np


def evaluate_on_even_grid(
    fun: Callable[[float], float], *, x_min: float, x_max: float, n_intervals: int
) -> tuple[np.ndarray, np.ndarray]:
    """Return the x-values that split ``[x_min, x_max]`` into `n_intervals` equal intervals, and `fun` at each of them.

    The first x-value is exactly `x_min`, and the last one exactly `x_max`.

    Where `fun` raises an exception or returns a value that is not a finite float, the value is NaN. Without numba's
    compilation, a function can return a complex number where its compiled form returns NaN; `float` raises for a
    complex number, so that value counts as NaN too.

    Returns:
        The x-values in ascending order and the values of `fun`, as float64 arrays of ``n_intervals + 1`` values each.
    """
    xs = np.array([x_min + (x_max - x_min) * idx / n_intervals for idx in range(n_intervals)] + [x_max])
    ys = np.full(len(xs), np.nan)
    for idx, x in enumerate(xs):
        try:
            y = float(fun(float(x)))
        except Exception:  # noqa: BLE001 — whatever fun raises counts as a value that is not finite
            y = math.nan
        if math.isfinite(y):
            ys[idx] = y
    return xs, ys
