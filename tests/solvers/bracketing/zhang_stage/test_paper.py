"""These tests assert that `ZhangStage` reproduces the results of Zhang (2011) and Stage (2013) that the package
docstring lists."""

import math

import pytest

from sunnbear.solvers import Bisection, ZhangStage, ZhangStageVariant

# These are the intervals of Zhang's Table 1, at the start and after each of the first 4 iterations.
_ZHANG_TABLE_1_INTERVALS = [
    (0.0, 4.0),
    (0.235070, 2.0),
    (0.710220, 1.117535),
    (0.862843, 0.913877),
    (0.865470, 0.888360),
]


@pytest.mark.parametrize("variant", ZhangStageVariant)
def test_the_intervals_of_zhang_s_table_1_are_reproduced(variant):
    """On ``cos(x) - x^3``, the first 5 intervals match Table 1 to its 6 decimals, for every variant, because no
    interpolated x-value lies outside the interval.

    ``f`` is positive below its only root in ``[0, 4]`` and negative above it, so the interval after each iteration lies
    between the largest x-value with a positive ``f`` and the smallest one with a negative ``f``.
    """
    # --- arrange ----------------------
    n_rows = len(_ZHANG_TABLE_1_INTERVALS)

    # --- act --------------------------
    result = ZhangStage(variant=variant).solve(
        lambda x: math.cos(x) - x**3, 0.0, 4.0, xtol=0.5e-5, max_fevals=60, history_enabled=True
    )

    # --- assert -----------------------
    intervals = []
    for i_row in range(n_rows):
        # Each iteration takes 2 evaluations, after the 2 at the interval bounds.
        evaluations = result.history[: 2 * (i_row + 1)]
        lower_bound = max(x for x, fx in evaluations if fx > 0.0)
        upper_bound = min(x for x, fx in evaluations if fx < 0.0)
        intervals.append((round(float(lower_bound), 6), round(float(upper_bound), 6)))
    assert intervals == _ZHANG_TABLE_1_INTERVALS


@pytest.mark.parametrize("variant", ZhangStageVariant)
@pytest.mark.parametrize(
    "f, a, b, root",
    [
        # The fourth evaluation finds the root of a line, where the paper states "3 or 4 function evaluations".
        pytest.param(lambda x: 1.0 - 0.75 * x, -10.0, 10.0, 4.0 / 3.0, id="section_3_6_line"),
        # Below x = 2/3, the function's inverse is a quadratic, which the interpolation reproduces.
        pytest.param(lambda x: math.sqrt(2.0 / 3.0 - x) - 0.1, 0.0, 0.66, 2.0 / 3.0 - 0.01, id="section_3_7_inverse"),
    ],
)
def test_the_first_interpolation_finds_the_root_where_the_inverse_of_f_is_at_most_quadratic(f, a, b, root, variant):
    """Where x is a linear or a quadratic function of ``f``, the first interpolated x-value is the root, up to
    rounding."""
    # --- act --------------------------
    result = ZhangStage(variant=variant).solve(f, a, b, xtol=1e-6, max_fevals=60, history_enabled=True)

    # --- assert -----------------------
    assert result.evaluated_x_values[3] == pytest.approx(root, rel=1e-13)


@pytest.mark.parametrize("variant", ZhangStageVariant)
def test_every_step_bisects_on_the_heaviside_function_of_section_3_11(variant):
    """On a function that takes only the values -0.5 and 0.5, `ZhangStage` evaluates the same x-values as `Bisection`,
    because the secant rule then also gives a midpoint."""

    # --- arrange ----------------------
    def heaviside(x: float) -> float:
        """Return the value of Stage's function: -0.5 up to ``x = 1/3``, and 0.5 above it."""
        if x <= 1.0 / 3.0:
            return -0.5
        else:
            return 0.5

    solve_kwargs = {"xtol": 1e-4, "max_fevals": 100, "history_enabled": True}
    bisection_x_values = Bisection().solve(heaviside, -10.0, 10.0, **solve_kwargs).evaluated_x_values

    # --- act --------------------------
    x_values = ZhangStage(variant=variant).solve(heaviside, -10.0, 10.0, **solve_kwargs).evaluated_x_values

    # --- assert -----------------------
    # An iteration evaluates 2 x-values before it checks the width, so `ZhangStage` can take 1 evaluation more.
    assert x_values[: len(bisection_x_values)] == bisection_x_values
    assert len(x_values) - len(bisection_x_values) in (0, 1)
