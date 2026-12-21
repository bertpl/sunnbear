"""These tests assert that the individual steps of `LZ3` follow its algorithm."""

import math
from collections.abc import Callable
from dataclasses import dataclass

import pytest

from sunnbear.solvers import LZ3
from tests.solvers.example_functions import cubic, line_with_a_kink


# ==================================================================================================
#  The step that a solve's history shows
# ==================================================================================================
@dataclass(frozen=True)
class _Step:
    """`_Step` holds the 3 x-values from which `LZ3` chooses a new x-value, and the chosen x-value.

    Attributes:
        x1: The older interval bound.
        x2: The newest x-value, which is the other interval bound.
        x3: The interval bound that ``x2`` replaced.
        f1, f2, f3: The values of ``f`` at ``x1``, ``x2`` and ``x3``.
        x: The x-value that the step evaluates.
        xtol: The solve's tolerance.
        n_failures_in_a_row: The number of steps in a row before this one that left the interval wider than 0.6
            times its previous width.
        is_after_step_with_inflection: Whether the previous step showed an inflection point.
    """

    x1: float
    x2: float
    x3: float
    f1: float
    f2: float
    f3: float
    x: float
    xtol: float
    n_failures_in_a_row: int
    is_after_step_with_inflection: bool

    @property
    def midpoint(self) -> float:
        """Return the interval's midpoint."""
        return 0.5 * (self.x1 + self.x2)

    @property
    def p(self) -> float:
        """Return the root of the line through ``f`` at the interval bounds."""
        return self._root_of_line(self.x1, self.f1, self.x2, self.f2)

    @property
    def q(self) -> float:
        """Return the root of the line through ``f`` at ``x2`` and ``x3``, or ``x1`` where that root lies
        outside the interval."""
        if self.f3 == self.f2:
            return self.x1
        root = self._root_of_line(self.x2, self.f2, self.x3, self.f3)
        if min(self.x1, self.x2) < root < max(self.x1, self.x2):
            return root
        else:
            return self.x1

    def x_at_xtol_from(self, bound: float) -> float:
        """Return the x-value inside the interval at a distance ``xtol`` from an interval bound."""
        return bound + math.copysign(self.xtol, self.midpoint - bound)

    def middle_of_p_and_q(self) -> float:
        """Return the middle of ``p`` and ``q``."""
        return 0.5 * (self.p + self.q)

    def has_inflection(self, fx: float) -> bool:
        """Return whether the step shows an inflection point, with ``fx`` the value of ``f`` at ``x``.

        Only a step that replaces ``x1`` can show one: the line through ``f`` at the 2 new interval bounds then has its
        root outside the range from ``p`` to ``q``.
        """
        if (fx > 0.0) == (self.f2 > 0.0):
            return False
        else:
            h = self._root_of_line(self.x2, self.f2, self.x, fx)
            return not min(self.p, self.q) <= h <= max(self.p, self.q)

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _root_of_line(x_a: float, f_a: float, x_b: float, f_b: float) -> float:
        """Return the root of the line through 2 points."""
        return x_a - f_a * (x_b - x_a) / (f_b - f_a)

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def for_each_step_of_solve(cls, f: Callable[[float], float], a: float, b: float, *, xtol: float) -> list["_Step"]:
        """Solve ``f`` on ``[a, b]`` with `LZ3` and return the steps after the evaluation of the midpoint."""
        result = LZ3().solve(f, a, b, xtol=xtol, max_fevals=500, history_enabled=True)
        (x_a, f_a), (x_b, f_b), (x2, f2), *evaluations = result.history
        if (f2 > 0.0) == (f_a > 0.0):
            x1, f1, x3, f3 = x_b, f_b, x_a, f_a
        else:
            x1, f1, x3, f3 = x_a, f_a, x_b, f_b
        steps: list[_Step] = []
        n_failures_in_a_row = 0
        is_after_step_with_inflection = False
        for x, fx in evaluations:
            step = cls(
                x1=x1,
                x2=x2,
                x3=x3,
                f1=f1,
                f2=f2,
                f3=f3,
                x=x,
                xtol=xtol,
                n_failures_in_a_row=n_failures_in_a_row,
                is_after_step_with_inflection=is_after_step_with_inflection,
            )
            steps.append(step)
            is_after_step_with_inflection = step.has_inflection(fx)
            # The new x-value replaces the bound where f has the same sign.
            if (fx > 0.0) == (f2 > 0.0):
                x3, f3 = x2, f2
            else:
                x3, f3 = x1, f1
                x1, f1 = x2, f2
            x2, f2 = x, fx
            if abs(x1 - x2) > 0.6 * abs(step.x1 - step.x2):
                n_failures_in_a_row += 1
            else:
                n_failures_in_a_row = 0
        return steps


# ==================================================================================================
#  Tests
# ==================================================================================================
@pytest.mark.parametrize(
    "f, a, b, xtol, i_step, n_failures_in_a_row, is_after_step_with_inflection, compute_expected_x",
    [
        pytest.param(cubic, 1.0, 2.0, 1e-6, 0, 0, False, _Step.middle_of_p_and_q, id="middle_with_extrapolation"),
        pytest.param(
            cubic,
            -1.0,
            2.0,
            1e-3,
            0,
            0,
            False,
            lambda step: 0.5 * (step.p + step.x1),
            id="middle_without_extrapolation",
        ),
        pytest.param(cubic, -1.0, 2.0, 1e-6, 1, 1, False, _Step.middle_of_p_and_q, id="middle_after_1_failure"),
        pytest.param(
            line_with_a_kink, -3.0, 7.0, 0.2, 4, 0, False, lambda step: step.x_at_xtol_from(step.x1), id="xtol_from_x1"
        ),
        pytest.param(
            lambda x: x * x * x,
            -1.0,
            2.0,
            0.2,
            0,
            0,
            False,
            lambda step: step.x_at_xtol_from(step.x2),
            id="xtol_from_x2",
        ),
        pytest.param(cubic, -3.0, 7.0, 1e-6, 2, 2, False, lambda step: step.midpoint, id="bisection_after_2_failures"),
        pytest.param(cubic, -3.0, 7.0, 1e-3, 3, 0, True, lambda step: step.midpoint, id="bisection_after_inflection"),
    ],
)
def test_the_failures_and_inflections_before_a_step_decide_its_x_value(
    f: Callable[[float], float],
    a: float,
    b: float,
    xtol: float,
    i_step: int,
    n_failures_in_a_row: int,
    is_after_step_with_inflection: bool,
    compute_expected_x: Callable[[_Step], float],
):
    """Each case reaches 1 step with the given number of failures in a row and the given outcome of the inflection test
    before it, and that step evaluates the x-value that the algorithm prescribes there."""
    # --- act --------------------------
    step = _Step.for_each_step_of_solve(f, a, b, xtol=xtol)[i_step]

    # --- assert -----------------------
    assert (step.n_failures_in_a_row, step.is_after_step_with_inflection) == (
        n_failures_in_a_row,
        is_after_step_with_inflection,
    )
    assert step.x == pytest.approx(compute_expected_x(step), rel=1e-13)
