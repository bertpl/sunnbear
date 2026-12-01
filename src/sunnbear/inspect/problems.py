"""This module re-exports `compute_function_plot_info`, which returns the points of a test problem's curves for a plot.

- `compute_function_plot_info` evaluates each curve on an even grid, calibrates the plot's y-range from all curves,
  and keeps as few points per curve as the tolerance allows;
- `FunctionPlotSettings` holds the plot's settings, and resolves the defaults that a caller leaves out;
- the result is a `FunctionPlotInfo`, which holds the settings with their defaults filled in and a `FunctionPlotCurve`
  per value of `c`.

How the points are chosen is described in the docstring of `compute_function_plot_info`.
"""

from sunnbear._core.problems.function_plot import (
    FunctionPlotCurve,
    FunctionPlotInfo,
    FunctionPlotSettings,
    compute_function_plot_info,
)

__all__ = ["FunctionPlotCurve", "FunctionPlotInfo", "FunctionPlotSettings", "compute_function_plot_info"]
