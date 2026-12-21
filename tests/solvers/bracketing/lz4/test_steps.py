"""These tests assert that the individual steps of `LZ4` follow its algorithm."""

import pytest

from sunnbear.solvers import LZ4, SolveStatus
from tests.solvers.example_functions import cubic


def _cubic_with_a_local_maximum(x: float) -> float:
    """Return ``x^3 - 2x + 2``, whose root is near -1.77 and which has a local maximum near -0.82."""
    return x**3 - 2.0 * x + 2.0


def test_the_second_step_is_the_third_order_step():
    """On `cubic` over ``[1, 2]``, `LZ4` evaluates the midpoint first, and then takes the third-order step from it, with
    the slope and the second derivative of the parabola through the 3 x-values."""
    # --- act --------------------------
    history = LZ4().solve(cubic, 1.0, 2.0, xtol=1e-9, max_fevals=60, history_enabled=True).history

    # --- assert -----------------------
    (x1, f1), (x3, f3), (x2, f2), (w, _) = history[:4]
    assert x2 == 1.5
    slope_12 = (f2 - f1) / (x2 - x1)
    h = 2.0 * ((f2 - f3) / (x2 - x3) - slope_12) / (x3 - x1)
    # g is the parabola's slope at x2, computed from its slope at the middle of x1 and x2.
    g = slope_12 + h * (x2 - 0.5 * (x1 + x2))
    assert w == pytest.approx(x2 - f2 / g - h * f2**2 / (2.0 * g**3), rel=1e-15)


def test_a_parabola_with_an_extremum_in_the_interval_leads_to_bisection():
    """On `_cubic_with_a_local_maximum` over ``[-3, 0]``, the first parabola has its maximum between -3 and 0, so the
    step after the midpoint is the midpoint of ``[-3, -1.5]``, the half with the root."""
    # --- act --------------------------
    result = LZ4().solve(_cubic_with_a_local_maximum, -3.0, 0.0, xtol=1e-9, max_fevals=60, history_enabled=True)

    # --- assert -----------------------
    assert result.evaluated_x_values[2:4] == (-1.5, -2.25)


@pytest.mark.parametrize(
    "f, a, b, sign",
    [
        pytest.param(cubic, 1.0, 2.0, -1.0, id="toward_lower_x"),
        pytest.param(lambda x: -cubic(-x), -2.0, -1.0, 1.0, id="toward_higher_x"),
    ],
)
def test_a_step_shorter_than_xtol_is_lengthened_to_xtol(f, a, b, sign):
    """On `cubic` and its mirror image, the 3rd step after the midpoint is shorter than ``xtol = 1e-3``, so `LZ4`
    evaluates at a distance of ``xtol`` from the interval bound with the smaller ``|f|``, toward the other bound."""
    # --- arrange ----------------------
    xtol = 1e-3

    # --- act --------------------------
    result = LZ4().solve(f, a, b, xtol=xtol, max_fevals=60, history_enabled=True)

    # --- assert -----------------------
    *_, x_previous, x_last = result.evaluated_x_values
    assert x_last == x_previous + sign * xtol
    assert result.status is SolveStatus.CONVERGED


def test_every_x_value_lies_inside_the_interval():
    """On ``x^5`` over ``[-1, 10]``, where some Newton steps point out of the interval, `LZ4` bisects at those
    steps, so every x-value lies strictly inside the interval of its iteration."""
    # --- act --------------------------
    result = LZ4().solve(lambda x: x**5, -1.0, 10.0, xtol=1e-14, max_fevals=300, history_enabled=True)

    # --- assert -----------------------
    assert result.status is SolveStatus.CONVERGED
    for (a, b), x in _intervals_and_steps(result.history):
        assert a < x < b


def test_an_interval_that_shrinks_slowly_is_bisected():
    """On ``x^3`` over ``[-1, 10]``, `LZ4` evaluates the midpoint of each interval that is wider than 0.595 times the
    interval of 3 iterations earlier."""
    # --- act --------------------------
    result = LZ4().solve(lambda x: x**3, -1.0, 10.0, xtol=1e-14, max_fevals=300, history_enabled=True)

    # --- assert -----------------------
    steps = _intervals_and_steps(result.history)
    widths = [b - a for (a, b), _ in steps]
    # steps[0] evaluates the midpoint of [a, b], and the widths before the first iteration are set large, so the test
    # first compares 2 real widths at steps[4], against the width at steps[1].
    slow_step_indices = [i for i in range(4, len(steps)) if widths[i] > 0.595 * widths[i - 3]]
    assert slow_step_indices
    for i in slow_step_indices:
        (a, b), x = steps[i]
        assert x == pytest.approx(0.5 * (a + b), rel=1e-12, abs=1e-15)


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
