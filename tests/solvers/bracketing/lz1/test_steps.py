"""These tests assert that the individual steps of `LZ1` follow its algorithm."""

import math
from collections.abc import Callable
from dataclasses import dataclass

import pytest

from sunnbear.solvers import LZ1, Interval
from tests.solvers.example_functions import cubic, decreasing_cubic, line_with_a_kink, quintic
from tests.solvers.solve_history import intervals_and_x_values


# ==================================================================================================
#  The step that `LZ1` records
# ==================================================================================================
@dataclass(frozen=True)
class _Step:
    """`_Step` holds the inputs to `LZ1`'s choice of a new x-value, and the chosen x-value.

    Attributes:
        interval: The interval before the step.
        x: The x-value that the step evaluates.
        r: The parabola's root.
        previous_r: The parabola's root of the previous step, or the initial interval's midpoint at the first step.
        xtol: The solve's tolerance.
        is_after_failure: Whether the previous step left the interval wider than 2/3 of its previous width.
        n_good_fits_in_a_row: The number of good fits in a row before the step.
    """

    interval: Interval
    x: float
    r: float
    previous_r: float
    xtol: float
    is_after_failure: bool
    n_good_fits_in_a_row: int

    @property
    def u(self) -> float:
        """Return the interval bound with the smaller ``|f|``."""
        if abs(self.interval.fa) < abs(self.interval.fb):
            return self.interval.a
        else:
            return self.interval.b

    def x_at_distance_from_u(self, distance: float) -> float:
        """Return the x-value at ``distance`` from ``u``, toward the other interval bound."""
        return self.u + math.copysign(distance, self.interval.midpoint - self.u)

    def x_of_cushion_interpolation(self) -> float:
        """Return the x-value that lies farther from ``u`` than ``r`` does, by half the distance between ``r`` and the
        previous ``r``."""
        return self.x_at_distance_from_u(abs(self.r - self.u) + 0.5 * abs(self.r - self.previous_r))


class _RecordingLZ1(LZ1):
    """`_RecordingLZ1` is `LZ1`, and records the parabola's roots and whether each fit is good."""

    def __init__(self) -> None:
        """Start without records."""
        self._rs: list[float] = []
        self._are_good_fits: list[bool] = []

    def solve_and_return_steps(self, f: Callable[[float], float], a: float, b: float, *, xtol: float) -> list[_Step]:
        """Solve ``f`` on ``[a, b]`` and return the steps after the evaluation of the midpoint."""
        result = self.solve(f, a, b, xtol=xtol, max_fevals=500, history_enabled=True)
        initial_midpoint = 0.5 * (a + b)
        steps: list[_Step] = []
        n_good_fits_in_a_row = 0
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
                    n_good_fits_in_a_row=n_good_fits_in_a_row,
                )
            )
            if self._are_good_fits[i]:
                n_good_fits_in_a_row += 1
            else:
                n_good_fits_in_a_row = 0
            previous_width = interval.width
        return steps

    def _parabola_root(self, x1: float, x2: float, a: float, b: float, c: float) -> float:
        """Return the root of `LZ1`, and record it."""
        r = LZ1._parabola_root(x1, x2, a, b, c)
        self._rs.append(r)
        return r

    def _is_good_fit(self, fw: float, gw: float, f1: float, f2: float, d: float, xtol: float) -> bool:
        """Return the answer of `LZ1`, and record it."""
        is_good_fit = LZ1._is_good_fit(fw, gw, f1, f2, d, xtol)
        self._are_good_fits.append(is_good_fit)
        return is_good_fit


class _LZ1WithParabolaRootsAtTheFarBound(_RecordingLZ1):
    """`_LZ1WithParabolaRootsAtTheFarBound` is `_RecordingLZ1` with every fit good, and with every parabola's root at
    the interval bound that has the larger ``|f|``."""

    def _parabola_root(self, x1: float, x2: float, a: float, b: float, c: float) -> float:
        """Return the bound with the larger ``|f|``, and record it."""
        # The parabola passes through f at both bounds: its value is c at x2 and a + b + c at x1.
        if abs(c) < abs(a + b + c):
            r = x1
        else:
            r = x2
        self._rs.append(r)
        return r

    def _is_good_fit(self, fw: float, gw: float, f1: float, f2: float, d: float, xtol: float) -> bool:
        """Return True, and record it."""
        self._are_good_fits.append(True)
        return True


# ==================================================================================================
#  Tests
# ==================================================================================================
@pytest.mark.parametrize(
    "f, a, b, xtol, i_step, n_good_fits_in_a_row, is_after_failure, compute_expected_x",
    [
        # These cases take cushion interpolation, also at its 2 minimum distances.
        pytest.param(
            cubic, 1.0, 2.0, 1e-6, 0, 0, False, _Step.x_of_cushion_interpolation, id="cushion_at_the_first_step"
        ),
        pytest.param(cubic, 1.0, 2.0, 1e-3, 1, 0, False, _Step.x_of_cushion_interpolation, id="cushion_by_default"),
        # The step before leaves 0.63 of the interval's width, which is less than 2/3.
        pytest.param(
            line_with_a_kink,
            -1.0,
            11.0,
            1e-6,
            2,
            0,
            False,
            _Step.x_of_cushion_interpolation,
            id="cushion_after_no_failure",
        ),
        pytest.param(
            decreasing_cubic,
            1.0,
            2.0,
            1e-6,
            4,
            1,
            False,
            lambda step: step.x_at_distance_from_u(step.interval.width / 10.0),
            id="cushion_of_a_tenth",
        ),
        pytest.param(
            cubic, 1.0, 2.0, 1e-2, 2, 1, False, lambda step: step.x_at_distance_from_u(step.xtol), id="cushion_of_xtol"
        ),
        # The fits before this step are good, not good, not good and good.
        pytest.param(
            line_with_a_kink,
            -3.0,
            7.0,
            0.2,
            4,
            1,
            False,
            _Step.x_of_cushion_interpolation,
            id="cushion_after_a_bad_fit_and_a_good_fit",
        ),
        # These cases take direct interpolation, also at its minimum distance.
        pytest.param(cubic, 1.0, 2.0, 1e-6, 5, 2, False, lambda step: step.r, id="direct_after_2_good_fits"),
        pytest.param(
            line_with_a_kink,
            0.0,
            10.0,
            0.5,
            2,
            2,
            True,
            lambda step: step.x_at_distance_from_u(step.xtol),
            id="direct_after_2_good_fits_and_failure",
        ),
        pytest.param(
            cubic,
            1.0,
            2.0,
            1e-8,
            7,
            3,
            False,
            lambda step: step.x_at_distance_from_u(step.xtol),
            id="direct_after_3_good_fits",
        ),
        pytest.param(line_with_a_kink, 0.0, 10.0, 0.2, 5, 4, False, lambda step: step.r, id="direct_past_the_midpoint"),
        # These cases bisect.
        pytest.param(
            lambda x: x**3,
            -1.0,
            2.0,
            1e-6,
            1,
            0,
            True,
            lambda step: step.interval.midpoint,
            id="bisection_after_failure",
        ),
        pytest.param(
            lambda x: math.sin(x) - 0.5,
            0.0,
            1.5,
            1e-6,
            6,
            3,
            True,
            lambda step: step.interval.midpoint,
            id="bisection_after_3_good_fits_and_failure",
        ),
        pytest.param(
            quintic,
            0.0,
            1.0,
            1e-6,
            0,
            0,
            False,
            lambda step: step.interval.midpoint,
            id="bisection_for_a_far_cushion_step",
        ),
    ],
)
def test_the_good_fits_and_failures_before_a_step_decide_its_x_value(
    f: Callable[[float], float],
    a: float,
    b: float,
    xtol: float,
    i_step: int,
    n_good_fits_in_a_row: int,
    is_after_failure: bool,
    compute_expected_x: Callable[[_Step], float],
):
    """Each case reaches 1 step with the given number of good fits in a row and the given outcome of the step before,
    and that step evaluates the x-value that the algorithm prescribes there."""
    # --- act --------------------------
    step = _RecordingLZ1().solve_and_return_steps(f, a, b, xtol=xtol)[i_step]

    # --- assert -----------------------
    assert (step.n_good_fits_in_a_row, step.is_after_failure) == (n_good_fits_in_a_row, is_after_failure)
    assert step.x == pytest.approx(compute_expected_x(step), rel=1e-15)


def test_a_cushion_step_goes_into_the_interval_where_the_parabola_s_root_equals_u():
    """On ``x^25``, the parabola's root rounds to the interval bound ``u`` in several steps, and `LZ1` then steps from
    ``u`` toward the other bound, whether ``u`` is the lower or the upper bound."""
    # --- act --------------------------
    steps = _RecordingLZ1().solve_and_return_steps(lambda x: x**25, -1.0, 4.0, xtol=1e-6)

    # --- assert -----------------------
    steps_from_u = [step for step in steps if step.r == step.u and not step.is_after_failure]
    assert {step.u == step.interval.a for step in steps_from_u} == {True, False}
    assert all(step.interval.a < step.x < step.interval.b for step in steps_from_u)


def test_direct_interpolation_at_the_far_bound_is_replaced_by_bisection():
    """Where the parabola's root equals the interval bound that is not ``u``, `LZ1` evaluates the interval's midpoint,
    because computing the next parabola's coefficients would otherwise divide by 0."""
    # --- arrange ----------------------
    solver = _LZ1WithParabolaRootsAtTheFarBound()

    # --- act --------------------------
    steps = solver.solve_and_return_steps(cubic, 1.0, 2.0, xtol=1e-3)

    # --- assert -----------------------
    steps_after_2_good_fits = [step for step in steps if step.n_good_fits_in_a_row == 2]
    assert steps_after_2_good_fits
    for step in steps_after_2_good_fits:
        assert step.r in {step.interval.a, step.interval.b} - {step.u}
        assert step.x == step.interval.midpoint
