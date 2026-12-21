"""These tests assert that the individual steps of `LZ2` follow its algorithm."""

import itertools

import pytest

from sunnbear.solvers import LZ2, SolveStatus
from tests.solvers.example_functions import cubic


def test_the_steps_after_0_1_and_2_failures_are_direct_interpolation_a_cushion_step_and_bisection():
    """On ``x^3`` over ``[-1, 2]``, the first 2 steps after the midpoint each leave more than 0.6 of the interval, so
    `LZ2` evaluates the parabola's root, then an x-value beyond the next parabola's root, and then the midpoint."""
    # --- act --------------------------
    result = LZ2().solve(lambda x: x**3, -1.0, 2.0, xtol=1e-9, max_fevals=300, history_enabled=True)

    # --- assert -----------------------
    # The root at 0 stays between -1 and the newest x-value, so each parabola uses -1 and the 2 newest x-values.
    x_direct, x_cushion, x_bisection = result.evaluated_x_values[3:6]
    r_1 = LZ2._parabola_root(-1.0, -1.0, 0.5, 0.5**3, 2.0, 2.0**3)
    r_2 = LZ2._parabola_root(-1.0, -1.0, r_1, r_1**3, 0.5, 0.5**3)
    assert x_direct == r_1
    assert x_cushion == pytest.approx(r_2 - 0.5 * (r_1 - r_2), rel=1e-15)
    assert x_bisection == pytest.approx(0.5 * (-1.0 + x_cushion), rel=1e-15)


def test_2_failures_in_a_row_are_followed_by_bisection():
    """On ``x^3`` over ``[-1, 10]``, `LZ2` evaluates the interval's midpoint each time that 2 steps in a row have left
    the interval wider than 0.6 times its previous width."""
    # --- act --------------------------
    result = LZ2().solve(lambda x: x**3, -1.0, 10.0, xtol=1e-14, max_fevals=300, history_enabled=True)

    # --- assert -----------------------
    steps = _intervals_and_steps(result.history)
    widths = [b - a for (a, b), _ in steps]
    is_failure = [False] + [width > 0.6 * previous for previous, width in itertools.pairwise(widths)]
    steps_after_2_failures = [steps[i] for i in range(1, len(steps)) if is_failure[i - 1] and is_failure[i]]
    assert steps_after_2_failures
    for (a, b), x in steps_after_2_failures:
        assert x == pytest.approx(0.5 * (a + b), rel=1e-12, abs=1e-15)


def test_a_cushion_step_is_at_least_a_hundredth_of_the_interval_s_width():
    """On `cubic` over ``[1, 2]``, the 5th step after the midpoint is a cushion step shorter than 1/100 of the
    interval's width, so `LZ2` evaluates at that distance from the bound with the smaller ``|f|``, the upper one."""
    # --- act --------------------------
    result = LZ2().solve(cubic, 1.0, 2.0, xtol=1e-9, max_fevals=60, history_enabled=True)

    # --- assert -----------------------
    (a, b), x = _intervals_and_steps(result.history)[5]
    assert abs(cubic(b)) < abs(cubic(a))
    assert x == pytest.approx(b - (b - a) / 100.0, rel=1e-15)


@pytest.mark.parametrize(
    "f, a, b, sign",
    [
        pytest.param(cubic, 1.0, 2.0, -1.0, id="toward_lower_x"),
        pytest.param(lambda x: -cubic(-x), -2.0, -1.0, 1.0, id="toward_higher_x"),
    ],
)
def test_a_direct_step_shorter_than_xtol_is_lengthened_to_xtol(f, a, b, sign):
    """On `cubic` and its mirror image, the 4th step after the midpoint is shorter than ``xtol = 1e-3``, so `LZ2`
    evaluates at a distance of ``xtol`` from the interval bound with the smaller ``|f|``, toward the other bound."""
    # --- arrange ----------------------
    xtol = 1e-3

    # --- act --------------------------
    result = LZ2().solve(f, a, b, xtol=xtol, max_fevals=60, history_enabled=True)

    # --- assert -----------------------
    *_, x_previous, x_last = result.evaluated_x_values
    assert x_last == x_previous + sign * xtol
    assert result.status is SolveStatus.CONVERGED


# ==================================================================================================
#  Helpers
# ==================================================================================================
def _intervals_and_steps(history: list[tuple[float, float]]) -> list[tuple[tuple[float, float], float]]:
    """Return, for each evaluation after the 2 interval bounds, the interval before it and its x-value.

    Args:
        history: The ``(x, f(x))`` pairs of a solve of an increasing function, starting with the 2 interval bounds.
    """
    a, b = history[0][0], history[1][0]
    steps = []
    for x, fx in history[2:]:
        steps.append(((a, b), x))
        if fx > 0.0:
            b = x
        else:
            a = x
    return steps
