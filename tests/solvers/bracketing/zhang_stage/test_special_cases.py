"""These tests assert how `ZhangStage` handles these special cases:

- a root at an x-value that it evaluates;
- function values whose products float64 cannot represent;
- rounding next to an interval bound.
"""

import math

import pytest

from sunnbear.solvers import Bisection, SolveStatus, ZhangStage, ZhangStageVariant
from tests.solvers.example_functions import cubic


@pytest.mark.parametrize("variant", ZhangStageVariant)
@pytest.mark.parametrize("sign", [1.0, -1.0])  # The 2 signs cover both interval orientations.
@pytest.mark.parametrize(
    "root, expected_x_values",
    [
        # The interpolation returns the midpoint itself, which the iteration evaluates a second time, as in the paper.
        pytest.param(0.5, (0.5, 0.5), id="root_at_midpoint"),
        pytest.param(0.25, (0.5, 0.25), id="root_at_interpolated_x_value"),
    ],
)
def test_an_exact_zero_ends_the_solve_after_the_iteration(root, expected_x_values, sign, variant):
    """An x-value where ``f`` is exactly 0 becomes an interval bound, and ends the solve once the iteration is
    complete."""
    # --- act --------------------------
    result = ZhangStage(variant=variant).solve(
        lambda x: sign * (x - root), 0.0, 1.0, xtol=1e-10, max_fevals=10, history_enabled=True
    )

    # --- assert -----------------------
    assert (result.x, result.status) == (root, SolveStatus.CONVERGED)
    assert result.evaluated_x_values[2:] == expected_x_values


@pytest.mark.parametrize("sign", [1.0, -1.0])
@pytest.mark.parametrize(
    "f_at_midpoint, expected_x",
    [
        pytest.param(2.0, 5.0 / 6.0, id="above_the_midpoint"),
        pytest.param(-2.0, 1.0 / 6.0, id="below_the_midpoint"),
    ],
)
def test_a_zero_at_the_interpolated_x_value_ends_the_solve_without_a_sign_change_next_to_it(
    f_at_midpoint, expected_x, sign
):
    """Where the interpolated x-value lands on a zero in the half where ``f`` does not change sign, the solve returns
    that zero, and does not continue on the other half."""
    # --- arrange ----------------------
    values_at_first_x_values = {0.0: -1.0, 0.5: f_at_midpoint, 1.0: 1.0}

    # --- act --------------------------
    result = ZhangStage(variant=ZhangStageVariant.SECANT).solve(
        lambda x: sign * values_at_first_x_values.get(float(x), 0.0), 0.0, 1.0, xtol=1e-6, max_fevals=60
    )

    # --- assert -----------------------
    assert (result.status, result.n_fevals) == (SolveStatus.CONVERGED, 4)
    assert result.x == pytest.approx(expected_x, rel=1e-14)


@pytest.mark.parametrize("variant", ZhangStageVariant)
@pytest.mark.parametrize("exponent", [-600, -40, 40, 600])
def test_scaling_f_by_a_power_of_2_changes_no_step(exponent, variant):
    """`ZhangStage` evaluates the same x-values on `cubic` and on `cubic` times a power of 2, also where the products of
    the function values overflow or underflow."""
    # --- arrange ----------------------
    solver = ZhangStage(variant=variant)
    solve_kwargs = {"xtol": 1e-10, "max_fevals": 100, "history_enabled": True}
    expected_result = solver.solve(cubic, -3.0, 7.0, **solve_kwargs)

    # --- act --------------------------
    result = solver.solve(lambda x: 2.0**exponent * cubic(x), -3.0, 7.0, **solve_kwargs)

    # --- assert -----------------------
    assert result.status is SolveStatus.CONVERGED
    assert result.evaluated_x_values == expected_result.evaluated_x_values


@pytest.mark.parametrize("variant", ZhangStageVariant)
def test_function_values_whose_difference_overflows_do_not_stop_the_solve(variant):
    """Where ``f(b) - f(a)`` exceeds the largest float, the solve still converges."""
    # --- act --------------------------
    result = ZhangStage(variant=variant).solve(
        lambda x: 1.7e308 * math.tanh(10.0 * (x - 0.3)), 0.0, 1.0, xtol=1e-6, max_fevals=100
    )

    # --- assert -----------------------
    assert result.status is SolveStatus.CONVERGED
    assert abs(result.x - 0.3) <= 1e-6


@pytest.mark.parametrize("variant", ZhangStageVariant)
def test_the_secant_rule_does_not_overflow_on_large_function_values(variant):
    """On a function that takes only the values -8e307 and 8e307, whose products with the interval's width overflow,
    the secant rule still gives midpoints, so the solve evaluates the same x-values as `Bisection`."""
    # --- arrange ----------------------
    solve_kwargs = {"xtol": 1.0, "max_fevals": 100, "history_enabled": True}

    def f(x: float) -> float:
        """Return -8e307 up to ``x = 300``, and 8e307 above it."""
        if x <= 300.0:
            return -8e307
        else:
            return 8e307

    bisection_x_values = Bisection().solve(f, 0.0, 1024.0, **solve_kwargs).evaluated_x_values

    # --- act --------------------------
    x_values = ZhangStage(variant=variant).solve(f, 0.0, 1024.0, **solve_kwargs).evaluated_x_values

    # --- assert -----------------------
    # An iteration evaluates 2 x-values before it checks the width, so `ZhangStage` can take 1 evaluation more.
    assert x_values[: len(bisection_x_values)] == bisection_x_values


def test_the_secant_rule_does_not_leave_the_interval_through_rounding():
    """Where ``f`` is tiny at an interval bound, the secant rule returns that bound, not an x-value just outside the
    interval, where ``f`` may not be defined."""
    # --- arrange ----------------------
    a, b = 1.151024984279273, 13.186980197824958

    def f(x: float) -> float:
        """Return a tiny negative value at ``a``, and 50 above it."""
        assert a <= x <= b
        if x == a:
            return -1e-20
        else:
            return 50.0

    # --- act --------------------------
    result = ZhangStage(variant=ZhangStageVariant.SECANT).solve(
        f, a, b, xtol=1e-6, max_fevals=100, history_enabled=True
    )

    # --- assert -----------------------
    assert result.evaluated_x_values[3] == a
    assert result.status is SolveStatus.CONVERGED
