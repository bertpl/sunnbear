"""`FunctionPlotSettings` refuses settings outside their range, resolves its defaults, and maps points to a plot."""

import numpy as np
import pytest

from sunnbear._core.problems.function_plot import FunctionPlotSettings


# ==================================================================================================
#  Checks
# ==================================================================================================
@pytest.mark.parametrize(
    "changes, message_expected",
    [
        pytest.param({"x_range": (1.0, 0.0)}, "x_range must hold its lower end first", id="x_range"),
        pytest.param({"y_range": (0.0, 0.0)}, "y_range must hold its lower end first", id="y_range"),
        pytest.param({"plot_tolerance": 0.0}, "plot_tolerance must lie between 0 and 1", id="plot_tolerance"),
        pytest.param({"n_grid_intervals": 0}, "n_grid_intervals must be at least 1", id="n_grid_intervals"),
        pytest.param({"max_n_points_per_curve": 1}, "max_n_points_per_curve must be at least 2", id="max_n_points"),
        pytest.param({"y_range_percentiles": (90.0, 10.0)}, "y_range_percentiles must be ascending", id="percentiles"),
        pytest.param({"y_range_margin_factor": -1.0}, "y_range_margin_factor must not be negative", id="margin"),
    ],
)
def test_settings_refuse_a_setting_outside_its_range(changes, message_expected):
    """Each setting outside its range raises `ValueError` with a message that names the setting."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match=message_expected):
        FunctionPlotSettings(**changes)


# ==================================================================================================
#  Resolving the defaults
# ==================================================================================================
@pytest.mark.parametrize(
    "changes, x_range_expected, n_grid_intervals_expected",
    [
        pytest.param({}, (-2.0, 2.0), 2000, id="defaults"),
        pytest.param({"x_range": (-1.0, 1.0), "n_grid_intervals": 10}, (-1.0, 1.0), 10, id="given"),
        pytest.param({"plot_tolerance": 0.003}, (-2.0, 2.0), 667, id="grid_from_tolerance"),
    ],
)
def test_settings_resolve_the_x_grid(changes, x_range_expected, n_grid_intervals_expected):
    """The x-range defaults to the interval, and the grid to ``ceil(2 / plot_tolerance)`` intervals."""
    # --- act --------------------------
    settings = FunctionPlotSettings(**changes).with_resolved_x_grid(interval=(-2.0, 2.0))

    # --- assert -----------------------
    assert (settings.x_range, settings.n_grid_intervals) == (x_range_expected, n_grid_intervals_expected)


@pytest.mark.parametrize("x_range", [(-3.0, 1.0), (-1.0, 3.0), (-3.0, 3.0)])
def test_settings_refuse_an_x_range_beyond_the_interval(x_range):
    """An x-range that reaches beyond the test problem's interval at either end raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="reaches beyond"):
        FunctionPlotSettings(x_range=x_range).with_resolved_x_grid(interval=(-2.0, 2.0))


@pytest.mark.parametrize(
    "grid_y_values, y_range_expected",
    [
        # The 10th and 90th percentiles are 10 and 90, so the margin adds 80 at each side.
        pytest.param(np.arange(101.0), (-70.0, 170.0), id="percentiles"),
        # More than 90 % of the values are 1, so the percentiles coincide, and the y-range is the range of the values.
        pytest.param(np.array([0.0] + [1.0] * 19), (0.0, 1.0), id="step"),
        pytest.param(np.array([np.nan, 3.0, 3.0]), (2.5, 3.5), id="constant"),
    ],
)
def test_settings_calibrate_the_y_range(grid_y_values, y_range_expected):
    """The y-range is the percentiles' range with a margin, or a fallback where that range is 0."""
    # --- act --------------------------
    settings = FunctionPlotSettings().with_resolved_y_range(grid_y_values=grid_y_values)

    # --- assert -----------------------
    assert settings.y_range == y_range_expected


def test_settings_keep_a_given_y_range():
    """A y-range that the caller gives is kept, whatever the values."""
    # --- act / assert -----------------
    assert FunctionPlotSettings(y_range=(0.0, 1.0)).with_resolved_y_range(grid_y_values=np.arange(5.0)).y_range == (
        0.0,
        1.0,
    )


def test_settings_refuse_to_calibrate_without_a_finite_value():
    """Without a finite value, calibrating the y-range raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="No curve has a finite value"):
        FunctionPlotSettings().with_resolved_y_range(grid_y_values=np.array([np.nan, np.nan]))


# ==================================================================================================
#  Plot coordinates
# ==================================================================================================
def test_settings_map_points_to_plot_coordinates_with_y_clipped():
    """x becomes a share of the x-range, and y a share of the y-range after clipping; NaN stays NaN."""
    # --- arrange ----------------------
    settings = FunctionPlotSettings(x_range=(0.0, 4.0), y_range=(-1.0, 1.0))

    # --- act --------------------------
    plot_x, plot_y = settings.to_plot_coordinates(np.array([0.0, 1.0, 2.0, 4.0]), np.array([-5.0, 0.0, np.nan, 5.0]))

    # --- assert -----------------------
    assert np.array_equal(plot_x, [0.0, 0.25, 0.5, 1.0])
    assert np.array_equal(plot_y, [0.0, 0.5, np.nan, 1.0], equal_nan=True)


@pytest.mark.parametrize("method", ["evaluate_on_grid", "to_plot_coordinates"])
def test_settings_refuse_to_use_ranges_that_are_not_resolved(method):
    """Evaluating the grid or mapping to plot coordinates before the ranges are resolved raises `ValueError`."""
    # --- arrange ----------------------
    arguments = {"evaluate_on_grid": (abs,), "to_plot_coordinates": (np.zeros(1), np.zeros(1))}[method]

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="not resolved yet"):
        getattr(FunctionPlotSettings(), method)(*arguments)
