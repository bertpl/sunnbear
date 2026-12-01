"""This package computes the points of a test problem's curves at several values of ``c``, for a plot that shows them.

- `FunctionPlotSettings` holds the plot's x-range and y-range, its tolerance, its grid's size and its largest number of
  points per curve, and resolves the defaults that a caller leaves out;
- `compute_function_plot_info` evaluates each curve on an even grid, calibrates the plot's y-range from all curves,
  and keeps per curve as few points as the tolerance allows; it returns a `FunctionPlotInfo` with a
  `FunctionPlotCurve` per value of ``c``.

The same machine, versions and arguments give the same points. A function such as ``sin`` can differ in its last bit
between platforms, which can move a percentile of the y-range or change whether a grid point is kept.
"""

from .compute import compute_function_plot_info
from .info import FunctionPlotCurve, FunctionPlotInfo
from .settings import FunctionPlotSettings
