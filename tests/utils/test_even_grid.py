"""`evaluate_on_even_grid` evaluates a function at evenly spaced x-values, with NaN where it has no finite value."""

import math

import numpy as np

from sunnbear._core.utils.even_grid import evaluate_on_even_grid


def test_evaluate_on_even_grid_spans_the_range_with_exact_ends():
    """The grid holds `n_intervals + 1` evenly spaced x-values whose ends are exactly `x_min` and `x_max`."""
    # --- act --------------------------
    grid_x, grid_y = evaluate_on_even_grid(lambda x: 2.0 * x, x_min=0.1, x_max=0.7, n_intervals=3)

    # --- assert -----------------------
    assert (grid_x[0], grid_x[-1]) == (0.1, 0.7)
    assert np.allclose(grid_x, [0.1, 0.3, 0.5, 0.7])
    assert np.array_equal(grid_y, 2.0 * grid_x)


def test_evaluate_on_even_grid_gives_nan_where_the_function_has_no_finite_value():
    """An exception, a value that is not finite and a complex value each give NaN."""

    # --- arrange ----------------------
    def fun(x: float) -> float:
        if x == 1.0:
            raise ZeroDivisionError
        elif x == 2.0:
            return math.inf
        elif x == 3.0:
            return complex(0.0, 1.0)  # ty: ignore[invalid-return-type]
        else:
            return x

    # --- act --------------------------
    _, grid_y = evaluate_on_even_grid(fun, x_min=0.0, x_max=4.0, n_intervals=4)

    # --- assert -----------------------
    assert np.array_equal(grid_y, [0.0, np.nan, np.nan, np.nan, 4.0], equal_nan=True)
