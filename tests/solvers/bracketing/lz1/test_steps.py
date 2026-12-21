"""These tests assert that the individual steps of `LZ1` follow its algorithm."""

import math
from collections.abc import Callable
from dataclasses import dataclass

import pytest

from sunnbear.solvers import LZ1, Interval
from tests.solvers.example_functions import cubic, decreasing_cubic, quintic
from tests.solvers.solve_history import intervals_and_x_values


# ==================================================================================================
#  The step that `LZ1` records
# ==================================================================================================
@dataclass(frozen=True)
class _Step:
    """`_Step` holds what `LZ1` knows when it chooses a new x-value, and the x-value that it then evaluates.

    Attributes:
        interval: The interval before the step.
        x: The x-value that the step evaluates.
        r: The parabola's root.
        previous_r: The parabola's root of the previous step, or the initial interval's midpoint at the first step.
        xtol: The solve's tolerance.
        is_after_failure: Whether the previous step left the interval wider than 2/3 of its width before.
        n_good_fits: The number of good fits in a row before the step.
    """

    interval: Interval
    x: float
    r: float
    previous_r: float
    xtol: float
    is_after_failure: bool
    n_good_fits: int

    @property
    def u(self) -> float:
        """The interval bound with the smaller ``|f|``."""
        if abs(self.interval.fa) < abs(self.interval.fb):
            return self.interval.a
        else:
            return self.interval.b

    def x_at_distance_from_u(self, distance: float) -> float:
        """Return the x-value at ``distance`` from ``u``, toward the other interval bound."""
        return self.u + math.copysign(distance, self.interval.midpoint - self.u)


class _RecordingLZ1(LZ1):
    """`_RecordingLZ1` is `LZ1`, and records the parabola's roots and whether each fit is good."""

    def __init__(self) -> None:
        """Start without records."""
        self._bounds = (math.nan, math.nan)
        self._rs: list[float] = []
        self._are_good_fits: list[bool] = []

    def steps(self, f: Callable[[float], float], a: float, b: float, *, xtol: float) -> list[_Step]:
        """Solve ``f`` on ``[a, b]`` and return the steps after the evaluation of the midpoint."""
        result = self.solve(f, a, b, xtol=xtol, max_fevals=500, history_enabled=True)
        initial_midpoint = 0.5 * (a + b)
        steps: list[_Step] = []
        n_good_fits = 0
        previous_width = b - a
        for i, (interval, x) in enumerate(intervals_and_x_values(result.history)[1:]):
            steps.append(
                _Step(
                    interval=interval,
                    x=x,
                    r=self._rs[i],
                    previous_r=self._rs[i - 1] if i > 0 else initial_midpoint,
                    xtol=xtol,
                    is_after_failure=interval.width > 2.0 / 3.0 * previous_width,
                    n_good_fits=n_good_fits,
                )
            )
            n_good_fits = n_good_fits + 1 if self._are_good_fits[i] else 0
            previous_width = interval.width
        return steps

    def _parabola_coefficients(
        self, x1: float, f1: float, x2: float, f2: float, x3: float, f3: float
    ) -> tuple[float, float, float]:
        """Return the coefficients of `LZ1`, and keep the interval bounds, which give ``t`` its meaning."""
        self._bounds = (x1, x2)
        return LZ1._parabola_coefficients(x1, f1, x2, f2, x3, f3)

    def _root_in_unit_interval(self, a: float, b: float, c: float) -> float:
        """Return the root of `LZ1`, and record it as an x-value."""
        t = LZ1._root_in_unit_interval(a, b, c)
        x1, x2 = self._bounds
        self._rs.append(x2 + t * (x1 - x2))
        return t

    def _is_good_fit(self, fw: float, gw: float, f1: float, f2: float, d: float, xtol: float) -> bool:
        """Return the answer of `LZ1`, and record it."""
        is_good_fit = LZ1._is_good_fit(fw, gw, f1, f2, d, xtol)
        self._are_good_fits.append(is_good_fit)
        return is_good_fit


# ==================================================================================================
#  The x-values that the algorithm prescribes for a step
# ==================================================================================================
def _x_of_cushion_interpolation(step: _Step) -> float:
    """Return the x-value past ``r``, seen from ``u``, by half the distance between ``r`` and the previous ``r``."""
    return step.x_at_distance_from_u(abs(step.r - step.u) + 0.5 * abs(step.r - step.previous_r))


def _x_at_a_tenth_of_the_width(step: _Step) -> float:
    """Return the x-value at 1/10 of the interval's width from ``u``."""
    return step.x_at_distance_from_u(step.interval.width / 10.0)


def _x_at_xtol(step: _Step) -> float:
    """Return the x-value at ``xtol`` from ``u``."""
    return step.x_at_distance_from_u(step.xtol)


def _x_of_direct_interpolation(step: _Step) -> float:
    """Return ``r``."""
    return step.r


def _midpoint(step: _Step) -> float:
    """Return the interval's midpoint."""
    return step.interval.midpoint


# ==================================================================================================
#  Tests
# ==================================================================================================
def _cube(x: float) -> float:
    """Return ``x^3``."""
    return x**3


def _square_minus_2(x: float) -> float:
    """Return ``x^2 - 2``, on which every fit of a parabola is good."""
    return x * x - 2.0


def _sine_minus_half(x: float) -> float:
    """Return ``sin(x) - 0.5``."""
    return math.sin(x) - 0.5


def _line_with_a_kink(x: float) -> float:
    """Return a function that rises with slope 1 below its root at 0.9, and with slope 10 above it."""
    if x < 0.9:
        return x - 0.9
    else:
        return 10.0 * (x - 0.9)


@pytest.mark.parametrize(
    "f, a, b, xtol, i_step, n_good_fits, is_after_failure, expected_x",
    [
        # --- cushion interpolation, with its 2 minimum distances ---
        pytest.param(cubic, 1.0, 2.0, 1e-6, 0, 0, False, _x_of_cushion_interpolation, id="cushion_at_the_first_step"),
        pytest.param(cubic, 1.0, 2.0, 1e-3, 1, 0, False, _x_of_cushion_interpolation, id="cushion_by_default"),
        # The step before leaves 0.63 of the interval's width, which is less than 2/3.
        pytest.param(
            _line_with_a_kink, -1.0, 11.0, 1e-6, 2, 0, False, _x_of_cushion_interpolation, id="cushion_after_success"
        ),
        pytest.param(
            decreasing_cubic, 1.0, 2.0, 1e-6, 4, 1, False, _x_at_a_tenth_of_the_width, id="cushion_of_a_tenth"
        ),
        pytest.param(cubic, 1.0, 2.0, 1e-2, 2, 1, False, _x_at_xtol, id="cushion_of_xtol"),
        # 3 good fits in a row and a fit that is not good come before this step's 1 good fit.
        pytest.param(cubic, 1.0, 2.0, 1e-12, 11, 1, False, _x_at_a_tenth_of_the_width, id="cushion_after_a_bad_fit"),
        # --- direct interpolation, with its minimum distance -------
        pytest.param(cubic, 1.0, 2.0, 1e-6, 5, 2, False, _x_of_direct_interpolation, id="direct_after_2_good_fits"),
        pytest.param(
            _square_minus_2, 0.0, 2.0, 1e-3, 2, 2, True, _x_at_xtol, id="direct_after_2_good_fits_and_failure"
        ),
        pytest.param(cubic, 1.0, 2.0, 1e-8, 7, 3, False, _x_at_xtol, id="direct_after_3_good_fits"),
        # --- bisection ---------------------------------------------
        pytest.param(_cube, -1.0, 2.0, 1e-6, 1, 0, True, _midpoint, id="bisection_after_failure"),
        pytest.param(
            _sine_minus_half, 0.0, 1.5, 1e-6, 6, 3, True, _midpoint, id="bisection_after_3_good_fits_and_failure"
        ),
        pytest.param(quintic, 0.0, 1.0, 1e-6, 0, 0, False, _midpoint, id="bisection_for_a_far_cushion"),
        pytest.param(_line_with_a_kink, 0.0, 10.0, 0.2, 5, 4, False, _midpoint, id="bisection_for_a_far_direct_step"),
    ],
)
def test_the_good_fits_and_failures_before_a_step_decide_its_x_value(
    f: Callable[[float], float],
    a: float,
    b: float,
    xtol: float,
    i_step: int,
    n_good_fits: int,
    is_after_failure: bool,
    expected_x: Callable[[_Step], float],
):
    """Each case reaches 1 step with the given number of good fits in a row and the given outcome of the step before,
    and that step evaluates the x-value that the algorithm prescribes there."""
    # --- act --------------------------
    step = _RecordingLZ1().steps(f, a, b, xtol=xtol)[i_step]

    # --- assert -----------------------
    assert (step.n_good_fits, step.is_after_failure) == (n_good_fits, is_after_failure)
    assert step.x == pytest.approx(expected_x(step), rel=1e-15)


def test_a_cushion_steps_into_the_interval_where_the_parabola_s_root_equals_u():
    """On ``x^25``, the parabola's root rounds to the interval bound ``u`` in several steps, and `LZ1` then steps from
    ``u`` toward the other bound, whether ``u`` is the lower or the upper bound."""
    # --- act --------------------------
    steps = _RecordingLZ1().steps(lambda x: x**25, -1.0, 4.0, xtol=1e-6)

    # --- assert -----------------------
    steps_from_u = [step for step in steps if step.r == step.u and not step.is_after_failure]
    assert {step.u == step.interval.a for step in steps_from_u} == {True, False}
    assert all(step.interval.a < step.x < step.interval.b for step in steps_from_u)
