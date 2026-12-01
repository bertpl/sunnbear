"""`FunctionPlotInfo` holds the points of a test problem's curves for 1 plot, 1 `FunctionPlotCurve` per value of c."""

import math
from typing import Self

import numpy as np
from pydantic import BaseModel, ConfigDict

from sunnbear._core.utils.polyline_simplification import simplify_polyline

from .settings import FunctionPlotSettings


# ==================================================================================================
#  FunctionPlotInfo
# ==================================================================================================
class FunctionPlotInfo(BaseModel):
    """A `FunctionPlotInfo` holds the points of a test problem's curves for 1 plot, and the settings that gave them.

    Attributes:
        problem_id: The id of the test problem, as its string.
        settings: The settings with every default that the caller left out filled in, the calibrated y-range among
            them.
        curves: One curve per value of ``c``, in the order of the values of ``c`` that the caller gave.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    problem_id: str
    settings: FunctionPlotSettings
    curves: tuple["FunctionPlotCurve", ...]


# ==================================================================================================
#  FunctionPlotCurve
# ==================================================================================================
class FunctionPlotCurve(BaseModel):
    """A `FunctionPlotCurve` holds the points of a test problem's curve at 1 value of ``c``.

    Attributes:
        x: The x-values of the points, in ascending order.
        y: The value of f at each point; ``None`` at the first point of a gap, where f raises an exception or returns a
            value that is not finite. A gap holds ``None``, not NaN, because JSON has no NaN.
        plot_tolerance_used: The tolerance at which the points were kept: the settings' `plot_tolerance`, or larger
            where the curve kept more than `max_n_points_per_curve` points at `plot_tolerance`.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    c: float
    x: tuple[float, ...]
    y: tuple[float | None, ...]
    plot_tolerance_used: float

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_grid(cls, *, c: float, grid_x: np.ndarray, grid_y: np.ndarray, settings: FunctionPlotSettings) -> Self:
        """Return the curve of the grid's points that `simplify_polyline` keeps in the plot coordinates of `settings`.

        The curve's x and y keep the grid's values; only the choice of points uses plot coordinates.

        Args:
            c: The value of ``c`` of the curve.
            grid_x: The x-values of the even grid.
            grid_y: The value of f at each x-value, NaN at a gap.
            settings: The resolved settings of the plot.
        """
        plot_x, plot_y = settings.to_plot_coordinates(grid_x, grid_y)
        kept_idxs, plot_tolerance_used = simplify_polyline(
            plot_x, plot_y, tolerance=settings.plot_tolerance, max_n_points=settings.max_n_points_per_curve
        )
        return cls(
            c=c,
            x=tuple(float(grid_x[idx]) for idx in kept_idxs),
            y=tuple(None if math.isnan(grid_y[idx]) else float(grid_y[idx]) for idx in kept_idxs),
            plot_tolerance_used=plot_tolerance_used,
        )


FunctionPlotInfo.model_rebuild()
