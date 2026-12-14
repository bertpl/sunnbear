"""`MCSolveSettings` holds the settings of a test problem's solves, 1 solve per tuple of a Monte Carlo tuple set."""

from dataclasses import dataclass

import numpy as np

from sunnbear._core.benchmark.mc_tuples import MCTuples, MCTuplesSize, load_mc_tuples
from sunnbear._core.problems.core import CRange, TestProblem

from .tolerances import DEFAULT_N_BISECTION_FEVALS, compute_xtol_range, max_fevals_for


# ==================================================================================================
#  MCSolveSettings
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class MCSolveSettings:
    """`MCSolveSettings` holds each solve's `xtol`, ``c`` and evaluation budget for a test problem, 1 solve per tuple.

    Each tuple ``(u, v)`` of `mc_tuples` sets the tolerance and the parameter of 1 solve:

    - ``u`` sets `xtol` log-uniformly within the range from `compute_xtol_range`;
    - ``v`` sets ``c`` linearly within `c_range`.

    Every solve has the same evaluation budget, `max_fevals`.

    Attributes:
        a: The lower bound of the test problem's interval.
        b: The upper bound of the test problem's interval.
        n_bisection_fevals: The number of evaluations that bisection spends on each solve, from which the `xtol` range
            and the evaluation budget follow.
        c_range: The range within which ``c`` is sampled.
        mc_tuples: The tuples, 1 per solve.
    """

    a: float
    b: float
    n_bisection_fevals: int
    c_range: CRange
    mc_tuples: MCTuples

    # --------------------------------------------------------------------------
    #  Settings per solve
    # --------------------------------------------------------------------------
    @property
    def xtols(self) -> np.ndarray:
        """Return the `xtol` of every tuple, ``xtol_min * (xtol_max / xtol_min)^u``, in tuple order.

        `xtol_min` and `xtol_max` are the bounds of the range from `compute_xtol_range`.
        """
        xtol_min, xtol_max = compute_xtol_range(a=self.a, b=self.b, n_bisection_fevals=self.n_bisection_fevals)
        return xtol_min * np.exp2(self.mc_tuples.u * np.log2(xtol_max / xtol_min))

    @property
    def cs(self) -> np.ndarray:
        """Return the ``c`` of every tuple, in tuple order."""
        return self.map_v_onto_c_range(self.mc_tuples.v, self.c_range)

    @property
    def max_fevals(self) -> int:
        """Return the evaluation budget of every solve, from `max_fevals_for`."""
        return max_fevals_for(n_bisection_fevals=self.n_bisection_fevals)

    @staticmethod
    def map_v_onto_c_range(v: np.ndarray, c_range: CRange) -> np.ndarray:
        """Return ``c = c_min + v * (c_max - c_min)`` for each `v`, so that ``c`` is uniform within `c_range`."""
        return c_range.c_min + v * (c_range.c_max - c_range.c_min)

    # --------------------------------------------------------------------------
    #  Factory methods
    # --------------------------------------------------------------------------
    @classmethod
    def from_test_problem(
        cls, problem: TestProblem, *, n_bisection_fevals: int, mc_tuples: MCTuples
    ) -> "MCSolveSettings":
        """Return the settings of a calibrated test problem's solves, taking `a`, `b` and the c-range from it."""
        return cls(
            a=problem.a,
            b=problem.b,
            n_bisection_fevals=n_bisection_fevals,
            c_range=problem.c_range,
            mc_tuples=mc_tuples,
        )

    @classmethod
    def from_test_problem_over_shipped_tuples(cls, problem: TestProblem) -> "MCSolveSettings":
        """Return the settings of `problem`'s solves over all shipped tuples, at `DEFAULT_N_BISECTION_FEVALS`.

        The tuples are those of the largest size of the shipped tuple set; the tuples of every smaller size are its
        first tuples, so a run of any size solves its tuples with these settings' first values.
        """
        return cls.from_test_problem(
            problem, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS, mc_tuples=load_mc_tuples(max(MCTuplesSize))
        )
