"""These tests assert that the individual steps of `ZhangStage` follow its algorithm.

Most tests use functions given by a few points, with straight lines between them, so that each test chooses the function
values of a step, and the expected x-values can be computed by hand.
"""

from collections.abc import Callable

import numpy as np
import pytest

from sunnbear.solvers import ZhangStage, ZhangStageVariant


def _piecewise_linear_function(*points: tuple[float, float]) -> Callable[[float], float]:
    """Return the function whose graph consists of straight lines through ``points``, sorted by x-value."""
    x_values, f_values = zip(*points, strict=True)
    return lambda x: float(np.interp(float(x), x_values, f_values))


def _first_x_values_after_bounds(
    f: Callable[[float], float], variant: ZhangStageVariant, *, n: int
) -> tuple[float, ...]:
    """Solve ``f`` on ``[0, 1]``, and return the first ``n`` x-values that follow the 2 interval bounds."""
    result = ZhangStage(variant=variant).solve(f, 0.0, 1.0, xtol=1e-6, max_fevals=100, history_enabled=True)
    return result.evaluated_x_values[2 : 2 + n]


# ==================================================================================================
#  The interpolated x-value
# ==================================================================================================
@pytest.mark.parametrize("variant", ZhangStageVariant)
@pytest.mark.parametrize(
    "f, expected_s",
    [
        # Inverse quadratic interpolation: s = 0*(1*2/(-2*-3)) + 1*(-1*2/(2*-1)) + 0.5*(-1*1/(3*1)).
        pytest.param(
            _piecewise_linear_function((0.0, -1.0), (0.5, 2.0), (1.0, 1.0)), 5.0 / 6.0, id="inverse_quadratic"
        ),
        # f(a) = f(c), so the secant rule on [0.5, 1] places s at 0.5 plus 1/4 of that half's width.
        pytest.param(
            _piecewise_linear_function((0.0, -1.0), (0.5, -1.0), (1.0, 3.0)), 0.625, id="secant_on_upper_half"
        ),
        # f(b) = f(c), so the secant rule on [0, 0.5] places s at 0 plus 1/4 of that half's width.
        pytest.param(_piecewise_linear_function((0.0, -1.0), (0.5, 3.0), (1.0, 3.0)), 0.125, id="secant_on_lower_half"),
    ],
)
def test_the_function_values_decide_the_interpolation_rule(f, expected_s, variant):
    """Every variant evaluates the midpoint, and then an x-value from inverse quadratic interpolation, or from the
    secant rule where the midpoint has the function value of an interval bound."""
    # --- act --------------------------
    c, s = _first_x_values_after_bounds(f, variant, n=2)

    # --- assert -----------------------
    assert c == 0.5
    assert s == pytest.approx(expected_s, rel=1e-14)


@pytest.mark.parametrize(
    "variant, distances_from_bound",
    [
        # The iteration keeps [0, 0.5], and the next iteration evaluates the midpoint of [0, 0.5]. f is a straight line
        # on [0, 0.5], so the next interpolation finds the root of f.
        pytest.param(ZhangStageVariant.MIDPOINT_ONLY, (0.25, 0.5 / 1.99), id="midpoint_only"),
        # s = 0.25 lies below the root 0.2513, so the iteration keeps [0.25, 0.5].
        pytest.param(ZhangStageVariant.BISECTION, (0.25, 0.375), id="bisection"),
        # s is the root of the straight line on [0, 0.5].
        pytest.param(ZhangStageVariant.SECANT, (0.5 / 1.99,), id="secant"),
    ],
)
@pytest.mark.parametrize("is_root_in_lower_half", [True, False])
def test_the_variant_decides_the_step_where_the_interpolated_x_value_lies_outside_the_interval(
    is_root_in_lower_half, variant, distances_from_bound
):
    """The function values -1, 0.99 and 1 place the interpolated x-value far outside ``[0, 1]``, and each variant then
    takes the step of its option on the half that holds the root."""
    # --- arrange ----------------------
    if is_root_in_lower_half:
        f = _piecewise_linear_function((0.0, -1.0), (0.5, 0.99), (1.0, 1.0))
        expected_x_values = distances_from_bound
    else:
        f = _piecewise_linear_function((0.0, -1.0), (0.5, -0.99), (1.0, 1.0))
        expected_x_values = tuple(1.0 - distance for distance in distances_from_bound)

    # --- act --------------------------
    c, *x_values = _first_x_values_after_bounds(f, variant, n=1 + len(expected_x_values))

    # --- assert -----------------------
    assert c == 0.5
    assert x_values == pytest.approx(expected_x_values, rel=1e-13)


# ==================================================================================================
#  The part of the interval that is kept
# ==================================================================================================
@pytest.mark.parametrize("sign", [1.0, -1.0])  # The 2 signs cover both interval orientations.
@pytest.mark.parametrize(
    "points, expected_interval",
    [
        # In these 3 cases, s = 5/6 lies above c.
        pytest.param([(0.0, -1.0), (0.5, 2.0), (0.8, -1.0), (0.9, -1.0), (1.0, 1.0)], (0.5, 5.0 / 6.0), id="c_to_s"),
        pytest.param([(0.0, -1.0), (0.5, 2.0), (1.0, 1.0)], (0.0, 0.5), id="a_to_c"),
        pytest.param([(0.0, -1.0), (0.5, -0.5), (0.9, -0.5), (1.0, 1.0)], (5.0 / 6.0, 1.0), id="s_to_b"),
        # In these 3 cases, s = 1/6 lies below c.
        pytest.param([(0.0, -1.0), (0.1, 1.0), (0.2, 1.0), (0.5, -2.0), (1.0, 1.0)], (1.0 / 6.0, 0.5), id="s_to_c"),
        pytest.param([(0.0, -1.0), (0.5, -2.0), (1.0, 1.0)], (0.5, 1.0), id="c_to_b"),
        pytest.param([(0.0, -1.0), (0.1, 0.5), (0.5, 0.5), (1.0, 1.0)], (0.0, 1.0 / 6.0), id="a_to_s"),
    ],
)
def test_an_iteration_keeps_a_part_where_f_changes_sign(points, expected_interval, sign):
    """An iteration keeps the part between ``c`` and ``s`` if ``f`` changes sign on it, and otherwise the outer part on
    which ``f`` changes sign; the next midpoint shows which part was kept."""
    # --- arrange ----------------------
    f = _piecewise_linear_function(*((x, sign * fx) for x, fx in points))

    # --- act --------------------------
    _, _, next_c = _first_x_values_after_bounds(f, ZhangStageVariant.SECANT, n=3)

    # --- assert -----------------------
    assert next_c == pytest.approx(0.5 * sum(expected_interval), rel=1e-14)
