"""These tests assert that `LZ4`, with the stopping criterion of its paper, reproduces the evaluation counts of Tables
II to VII of its paper, and that its first iterates are those of Table I."""

import math
from collections.abc import Callable

import pytest

from sunnbear.solvers import LZ4, SolveResult
from tests.solvers.paper_problems import PaperProblem
from tests.solvers.paper_problems.le import LeFunctions1To12Problem, ToleranceFunction

from .paper_problems import CRITERION_D, ROWS

# 2^-975 is the smallest positive single-precision number of the paper's computer, a CDC Cyber 171.
_CDC_SMALLEST_POSITIVE_NUMBER = 2.0**-975


def test_the_rows_of_tables_ii_to_vii_name_every_problem_of_the_tables():
    """The rows of Tables II to VII cover every member of `LeFunctions1To12Problem`."""
    # --- assert -----------------------
    assert {problem.name for problem, _ in ROWS} == {member.value.name for member in LeFunctions1To12Problem}


@pytest.mark.parametrize("problem, delta", ROWS, ids=str)
def test_the_evaluation_counts_of_tables_ii_to_vii_of_the_paper_are_reproduced(
    problem: PaperProblem, delta: ToleranceFunction
):
    """On every row of the paper's Tables II to VII, `LZ4` with the paper's stopping criterion takes the published
    count of evaluations, within the row's allowed deviation."""
    # --- act --------------------------
    result = _LZ4WithPaperStoppingCriterion(delta).solve_as_the_paper_s_program(problem.f, problem.a, problem.b)

    # --- assert -----------------------
    problem.assert_reproduced_by(result)


def test_the_underflow_of_the_paper_s_computer_explains_the_count_of_x_to_the_power_25():
    """Where ``x^25`` underflows to 0 as on the paper's computer, `LZ4` takes exactly the published 41 evaluations."""
    # --- arrange ----------------------
    problem = LeFunctions1To12Problem.F11_N25.with_n_fevals(41)

    def f_with_cdc_underflow(x: float) -> float:
        """Return ``x^25``, or 0 where the paper's computer cannot represent it."""
        fx = problem.f(x)
        if abs(fx) < _CDC_SMALLEST_POSITIVE_NUMBER:
            return 0.0
        else:
            return fx

    # --- act --------------------------
    result = _LZ4WithPaperStoppingCriterion(CRITERION_D).solve_as_the_paper_s_program(
        f_with_cdc_underflow, problem.a, problem.b
    )

    # --- assert -----------------------
    problem.assert_reproduced_by(result)


def test_the_first_iterates_are_those_of_table_i_of_the_paper():
    """On ``sin(x) - x/2`` over ``[pi/2, pi]``, the first 3 x-values after the midpoint are the 3 of the paper's Table
    I, which come from the third-order step alone."""
    # --- act --------------------------
    result = LZ4().solve(
        lambda x: math.sin(x) - 0.5 * x, 0.5 * math.pi, math.pi, xtol=1e-6, max_fevals=20, history_enabled=True
    )

    # --- assert -----------------------
    # The history starts with the 2 interval bounds and the midpoint.
    assert [round(x, 5) for x in result.evaluated_x_values[3:6]] == [1.85467, 1.89587, 1.89549]


# ==================================================================================================
#  Helpers
# ==================================================================================================
class _LZ4WithPaperStoppingCriterion(LZ4):
    """`_LZ4WithPaperStoppingCriterion` is `LZ4` with a tolerance function ``delta`` of the paper, and with the paper's
    stopping criterion and return value at ``eps_y = 0``; `solve_as_the_paper_s_program` adds the starting interval of
    the paper's program."""

    def __init__(self, delta: ToleranceFunction) -> None:
        """Use ``delta`` for the stopping criterion and the smallest step."""
        self._paper_delta = delta

    def solve_as_the_paper_s_program(self, f: Callable[[float], float], a: float, b: float) -> SolveResult:
        """Solve on the starting interval of the paper's program: ``[a, (a + b)/2]`` where that half brackets the
        root, and ``[a, b]`` otherwise."""
        midpoint = 0.5 * (a + b)
        if f(a) * f(midpoint) <= 0.0:
            b = midpoint
        # The stopping criterion uses delta, so the solve ignores xtol.
        return self.solve(f, a, b, xtol=1e-14, max_fevals=200)

    def _delta(self, u: float, xtol: float) -> float:
        """Return the paper's ``delta(u)``."""
        return self._paper_delta(u)

    def _root_if_converged(self, x1: float, f1: float, x2: float, f2: float, xtol_doubled: float) -> float | None:
        """Return ``u``, the interval bound with the smaller ``|f|``, once ``f(u) = 0`` or the interval is at most
        ``2*delta(u)`` wide, or ``None`` if the solve continues."""
        if abs(f1) < abs(f2):
            u, fu = x1, f1
        else:
            u, fu = x2, f2
        if fu == 0.0 or abs(x1 - x2) <= 2.0 * self._paper_delta(u):
            return u
        else:
            return None
