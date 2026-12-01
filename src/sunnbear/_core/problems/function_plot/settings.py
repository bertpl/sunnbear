"""`FunctionPlotSettings` holds the settings of a test problem's plot, and resolves the defaults that a caller omits."""

import math
from collections.abc import Callable
from typing import Self

import numpy as np
from pydantic import BaseModel, ConfigDict, model_validator

from sunnbear._core.utils.even_grid import evaluate_on_even_grid


# ==================================================================================================
#  FunctionPlotSettings
# ==================================================================================================
class FunctionPlotSettings(BaseModel):
    """`FunctionPlotSettings` holds the settings of a test problem's plot.

    A field left at ``None`` takes its default when `compute_function_plot_info` resolves the settings, and the
    `FunctionPlotInfo` that `compute_function_plot_info` returns holds the resolved copy, with every field set.

    The tolerance applies in plot coordinates: x as a share of the x-range, and y clipped to the y-range and as a share
    of it. So the same tolerance applies to both axes.

    Attributes:
        x_range: The x-range of the plot, inside the test problem's interval; default: the interval.
        y_range: The y-range of the plot; default: calibrated from the values of all curves on their even grids:

            - the range between the 2 percentiles of `y_range_percentiles`, widened at each side by
              `y_range_margin_factor` times the span between them;
            - the range of the finite values, where that span is 0;
            - a span of 1 centered on the value, where all finite values are equal.
        plot_tolerance: The largest distance, in plot coordinates, of a curve's value at a grid point from the line
            between the kept points on either side of it.
        n_grid_intervals: The number of equal intervals of the even grid on which each curve is evaluated; default:
            ``ceil(2 / plot_tolerance)``, so that grid points lie at most half the tolerance apart in plot coordinates,
            and the grid locates a jump to within the tolerance.
        max_n_points_per_curve: The largest number of points per curve; for a curve that keeps more points at
            `plot_tolerance`, the tolerance is widened until at most this many remain, as
            `FunctionPlotCurve.plot_tolerance_used` reports.
        y_range_percentiles: The lower and upper percentile, from 0 to 100, of the calibrated y-range.
        y_range_margin_factor: The margin at each side of the calibrated y-range, as a multiple of the span between
            the percentiles.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    x_range: tuple[float, float] | None = None
    y_range: tuple[float, float] | None = None
    plot_tolerance: float = 0.001
    n_grid_intervals: int | None = None
    max_n_points_per_curve: int = 1000
    y_range_percentiles: tuple[float, float] = (10.0, 90.0)
    y_range_margin_factor: float = 1.0

    @model_validator(mode="after")
    def _check_values(self) -> Self:
        """Refuse a setting outside its range.

        Raises:
            ValueError: If a range's lower end is not below its upper end, or a number is outside its range.
        """
        for name, value_range in (("x_range", self.x_range), ("y_range", self.y_range)):
            if value_range is not None and not value_range[0] < value_range[1]:
                raise ValueError(f"{name} must hold its lower end first (got {value_range}).")
        lower_percentile, upper_percentile = self.y_range_percentiles
        if not 0.0 < self.plot_tolerance < 1.0:
            raise ValueError(f"plot_tolerance must lie between 0 and 1 (got {self.plot_tolerance}).")
        elif self.n_grid_intervals is not None and self.n_grid_intervals < 1:
            raise ValueError(f"n_grid_intervals must be at least 1 (got {self.n_grid_intervals}).")
        elif self.max_n_points_per_curve < 2:
            raise ValueError(f"max_n_points_per_curve must be at least 2 (got {self.max_n_points_per_curve}).")
        elif not 0.0 <= lower_percentile < upper_percentile <= 100.0:
            raise ValueError(
                f"y_range_percentiles must be ascending and lie within 0 to 100 (got {self.y_range_percentiles})."
            )
        elif self.y_range_margin_factor < 0.0:
            raise ValueError(f"y_range_margin_factor must not be negative (got {self.y_range_margin_factor}).")
        else:
            return self

    # --------------------------------------------------------------------------
    #  Resolving the defaults
    # --------------------------------------------------------------------------
    def with_resolved_x_grid(self, *, interval: tuple[float, float]) -> Self:
        """Return a copy with `x_range` and `n_grid_intervals` set, from the test problem's interval and the tolerance.

        Raises:
            ValueError: If `x_range` reaches beyond `interval`: a formula is built to return a finite value only inside
                its interval.
        """
        x_range = self.x_range if self.x_range is not None else interval
        if not (interval[0] <= x_range[0] and x_range[1] <= interval[1]):
            raise ValueError(f"x_range {x_range} reaches beyond the test problem's interval {interval}.")
        elif self.n_grid_intervals is not None:
            return self.model_copy(update={"x_range": x_range})
        else:
            return self.model_copy(
                update={"x_range": x_range, "n_grid_intervals": math.ceil(2.0 / self.plot_tolerance)}
            )

    def with_resolved_y_range(self, *, all_grid_y: np.ndarray) -> Self:
        """Return a copy with `y_range` set, calibrated from the values of all curves on their even grids, NaN at gaps.

        Raises:
            ValueError: If `y_range` is not set and no value is finite.
        """
        finite_values = all_grid_y[np.isfinite(all_grid_y)]
        if self.y_range is not None:
            return self
        elif len(finite_values) == 0:
            raise ValueError("No curve has a finite value on its grid, so no y-range can be calibrated.")
        else:
            lower, upper = (float(value) for value in np.percentile(finite_values, self.y_range_percentiles))
            span = upper - lower
            if span > 0.0:
                y_range = (lower - self.y_range_margin_factor * span, upper + self.y_range_margin_factor * span)
            elif finite_values.min() < finite_values.max():
                y_range = (float(finite_values.min()), float(finite_values.max()))
            else:
                y_range = (lower - 0.5, lower + 0.5)
            return self.model_copy(update={"y_range": y_range})

    # --------------------------------------------------------------------------
    #  Grid and plot coordinates
    # --------------------------------------------------------------------------
    def evaluate_on_grid(self, fun: Callable[[float], float]) -> tuple[np.ndarray, np.ndarray]:
        """Return the x-values of the even grid and `fun` at each of them, NaN where `fun` has no finite value.

        Raises:
            ValueError: If the x-grid is not resolved yet, with `with_resolved_x_grid`.
        """
        if self.x_range is None or self.n_grid_intervals is None:
            raise ValueError("The x-grid is not resolved yet; resolve it with with_resolved_x_grid.")
        else:
            x_min, x_max = self.x_range
            return evaluate_on_even_grid(fun, x_min=x_min, x_max=x_max, n_intervals=self.n_grid_intervals)

    def to_plot_coordinates(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Return x as a share of the x-range, and y clipped to the y-range and as a share of it; NaN stays NaN.

        Raises:
            ValueError: If the x-range or the y-range is not resolved yet.
        """
        if self.x_range is None or self.y_range is None:
            raise ValueError("The x-range or the y-range is not resolved yet; resolve them before plotting.")
        else:
            (x_min, x_max), (y_min, y_max) = self.x_range, self.y_range
            return (x - x_min) / (x_max - x_min), (np.clip(y, y_min, y_max) - y_min) / (y_max - y_min)
