"""`compute_function_plot_info` returns 1 curve per value of c, with a shared y-range, the same on every call."""

import itertools
import json
import math

import pytest

from sunnbear._core.problems.core import CRange, FormulaRegistry
from sunnbear._core.problems.function_plot import FunctionPlotSettings, compute_function_plot_info


@pytest.fixture
def cubic():
    """Return the example cubic ``x^3 - 0.2*x - c`` on ``[-2, 2]``."""
    return FormulaRegistry.candidate_from_id("f99.801[p1=0.2]").calibrated(CRange(c_min=-1.0, c_max=1.0))


def test_compute_returns_1_curve_per_value_of_c_with_the_resolved_settings(cubic):
    """Each curve holds its value of c and the grid's ends, and the result holds settings with every field set."""
    # --- act --------------------------
    info = compute_function_plot_info(cubic, c_values=[-1.0, 0.0, 1.0])

    # --- assert -----------------------
    assert info.problem_id == "f99.801[p1=0.2]"
    assert [curve.c for curve in info.curves] == [-1.0, 0.0, 1.0]
    assert all((curve.x[0], curve.x[-1]) == (-2.0, 2.0) for curve in info.curves)
    assert all(value is not None for value in info.settings.model_dump().values())


def test_compute_keeps_each_curve_within_the_tolerance(cubic):
    """Between 2 kept points of a curve, f deviates from the line between them by at most twice the tolerance.

    The tolerance holds only at the grid's points, in plot coordinates; this test also checks points between them, where
    the cubic departs from a straight line by little, so it allows twice the tolerance. The y-range is wide enough here
    that no value is clipped.
    """
    # --- arrange ----------------------
    settings = FunctionPlotSettings(y_range=(-20.0, 20.0))

    # --- act --------------------------
    curve = compute_function_plot_info(cubic, c_values=[0.5], settings=settings).curves[0]

    # --- assert -----------------------
    f = cubic.build_x_fun(0.5)
    points = list(zip(curve.x, curve.y, strict=True))
    for (x_left, y_left), (x_right, y_right) in itertools.pairwise(points):
        for share in (0.25, 0.5, 0.75):
            x = x_left + share * (x_right - x_left)
            deviation = abs(f(x) - (y_left + share * (y_right - y_left))) / 40.0
            assert deviation <= 2 * settings.plot_tolerance


def test_compute_gives_the_same_result_on_every_call(cubic):
    """Repeated calls with the same arguments return equal results."""
    # --- act / assert -----------------
    assert compute_function_plot_info(cubic, c_values=[0.0, 0.7]) == compute_function_plot_info(
        cubic, c_values=[0.0, 0.7]
    )


def test_compute_marks_a_gap_with_none_in_its_json():
    """Where f raises, the curve's y holds `None`, which its JSON writes as null."""

    # --- arrange ----------------------
    class _ProblemWithGap:
        id = "example-with-gap"
        a, b = -1.0, 1.0

        @staticmethod
        def build_x_fun(c: float):
            def f(x: float) -> float:
                if x > 0.0:
                    return 1.0 / x
                else:
                    return math.log(x)

            return f

    # --- act --------------------------
    info = compute_function_plot_info(
        _ProblemWithGap(), c_values=[0.0], settings=FunctionPlotSettings(n_grid_intervals=4)
    )  # ty: ignore[invalid-argument-type]

    # --- assert -----------------------
    assert json.loads(info.model_dump_json())["curves"][0]["y"][:2] == [None, 2.0]


def test_compute_refuses_an_empty_list_of_values_of_c(cubic):
    """Without a value of c, `compute_function_plot_info` raises `ValueError`."""
    # --- act / assert -----------------
    with pytest.raises(ValueError, match="at least 1 value of c"):
        compute_function_plot_info(cubic, c_values=[])
