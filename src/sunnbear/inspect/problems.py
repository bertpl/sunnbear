"""This module re-exports `compute_function_plot_info`, which returns the points of a test problem's curves for a plot.

- `compute_function_plot_info(problem, c_values=..., settings=...)` evaluates each curve on an even grid, calibrates
  the plot's y-range from all curves, and keeps per curve as few points as a tolerance on the true curve allows;
- `FunctionPlotSettings` holds the plot's x-range, y-range, tolerance, grid size and largest number of points per
  curve;
- the result is a `FunctionPlotInfo`, with the settings, their defaults filled in, and a `FunctionPlotCurve` per value
  of `c`.

How the points are chosen is described in the docstring of the implementation package,
`sunnbear._core.problems.function_plot`.
"""

from sunnbear._core.problems.function_plot import (
    FunctionPlotCurve,
    FunctionPlotInfo,
    FunctionPlotSettings,
    compute_function_plot_info,
)

__all__ = ["FunctionPlotCurve", "FunctionPlotInfo", "FunctionPlotSettings", "compute_function_plot_info"]
