"""`compute_function_plot_info` computes the points of a test problem's curves at several values of c, for 1 plot."""

from collections.abc import Sequence

import numpy as np

from sunnbear._core.problems.core import TestProblem

from .info import FunctionPlotCurve, FunctionPlotInfo
from .settings import FunctionPlotSettings


def compute_function_plot_info(
    problem: TestProblem, *, c_values: Sequence[float], settings: FunctionPlotSettings | None = None
) -> FunctionPlotInfo:
    """Return the points of `problem`'s curves at `c_values`, for 1 plot with a shared x-range and y-range.

    `compute_function_plot_info` runs these steps:

    - the settings' defaults for the x-range and the grid's size are resolved, from the test problem's interval and
      the tolerance;
    - each curve is evaluated on the same even grid of x-values;
    - the y-range, unless the settings give it, is calibrated from the values of all curves on the grid;
    - each curve keeps as few grid points as the rule of `simplify_polyline` allows, so that every dropped point lies
      within the tolerance of the line between the kept points beside it, in plot coordinates.

    Args:
        problem: The test problem whose curves are computed.
        c_values: The values of ``c``, 1 curve per value; a value may lie outside the test problem's c-range.
        settings: The plot's settings; default: `FunctionPlotSettings` with every default.

    Raises:
        ValueError: If `c_values` is empty, the settings' x-range reaches beyond the test problem's interval, or the
            y-range must be calibrated and no curve has a finite value on the grid.
    """
    if not c_values:
        raise ValueError("compute_function_plot_info needs at least 1 value of c.")
    else:
        if settings is None:
            settings = FunctionPlotSettings()
        settings = settings.with_resolved_x_grid(interval=(problem.a, problem.b))
        grid_points_per_curve = [settings.evaluate_on_grid(problem.build_x_fun(c)) for c in c_values]
        settings = settings.with_resolved_y_range(
            all_grid_y=np.concatenate([grid_y for _, grid_y in grid_points_per_curve])
        )
        return FunctionPlotInfo(
            problem_id=str(problem.id),
            settings=settings,
            curves=tuple(
                FunctionPlotCurve.from_grid(c=c, grid_x=grid_x, grid_y=grid_y, settings=settings)
                for c, (grid_x, grid_y) in zip(c_values, grid_points_per_curve, strict=True)
            ),
        )
