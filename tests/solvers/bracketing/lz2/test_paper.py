"""These tests assert that `LZ2` reproduces the evaluation counts of Tables 1 to 6 of its paper, when it runs with the
minimum step, the linear interpolation, the stopping criterion and the starting interval behind those counts."""

import pytest

from sunnbear.solvers import LZ2, SolveResult
from tests.solvers.paper_problems import PaperProblem
from tests.solvers.paper_problems.le import LeFunctions1To12Problem, ToleranceFunction

from .paper_problems import ROWS


def test_the_rows_of_tables_1_to_6_name_every_problem_of_the_tables():
    """The rows of Tables 1 to 6 cover every member of `LeFunctions1To12Problem`."""
    # --- assert -----------------------
    assert {problem.name for problem, _ in ROWS} == {member.value.name for member in LeFunctions1To12Problem}


@pytest.mark.parametrize("problem, tolerance_function", ROWS, ids=str)
def test_the_evaluation_counts_of_tables_1_to_6_of_the_paper_are_reproduced(
    problem: PaperProblem, tolerance_function: ToleranceFunction
):
    """On every row of the paper's Tables 1 to 6, `LZ2` with the details of the paper's program takes the published
    count of evaluations, within the row's allowed deviation."""
    # --- arrange ----------------------
    solver = _LZ2WithPaperProgramDetails(problem, tolerance_function)

    # --- act --------------------------
    result = solver.solve_as_the_paper_s_program()

    # --- assert -----------------------
    problem.assert_reproduced_by(result)


# ==================================================================================================
#  Helpers
# ==================================================================================================
class _LZ2WithPaperProgramDetails(LZ2):
    """`_LZ2WithPaperProgramDetails` is `LZ2` with the paper's ``delta_0`` and linear interpolation, and with the
    stopping criterion of its published counts; `solve_as_the_paper_s_program` adds the starting interval of the
    paper's program."""

    def __init__(self, problem: PaperProblem, tolerance_function: ToleranceFunction) -> None:
        """End a solve of ``problem`` once its estimate lies within the tolerance of the problem's root."""
        self._problem = problem
        self._root = problem.find_root()
        self._root_tolerance = tolerance_function(self._root)

    def solve_as_the_paper_s_program(self) -> SolveResult:
        """Solve the problem on the starting interval of the paper's program: ``[a, (a + b)/2]`` where ``f`` has
        opposite signs at its bounds, and ``[a, b]`` otherwise, also where ``f`` is 0 at the midpoint."""
        f, a, b = self._problem.f, self._problem.a, self._problem.b
        midpoint = 0.5 * (a + b)
        if f(a) * f(midpoint) < 0.0:
            b = midpoint
        # The stopping criterion and delta_0 are the paper's, so the solve ignores xtol.
        return self.solve(f, a, b, xtol=1e-14, max_fevals=200)

    @staticmethod
    def _delta_0(u: float, xtol: float) -> float:
        """Return the paper's ``delta_0 = eps*(1 + |u|)``, with ``eps = 1e-14`` as in the paper's runs."""
        return 1e-14 * (1.0 + abs(u))

    def _root_if_converged(self, x1: float, f1: float, x2: float, f2: float, xtol_doubled: float) -> float | None:
        """Return ``u``, the interval bound with the smaller ``|f|``, once it lies close enough to the root or
        ``f(u) = 0``, or ``None`` if the solve continues."""
        if abs(f2) < abs(f1):
            u, fu = x2, f2
        else:
            u, fu = x1, f1
        if fu == 0.0 or abs(u - self._root) <= self._root_tolerance:
            return u
        else:
            return None

    @staticmethod
    def _parabola_root(x1: float, f1: float, x2: float, f2: float, x3: float, f3: float) -> float:
        """Return the root of the line through ``x1`` and ``x2`` where the parabola's quadratic coefficient is below
        1e-10 in magnitude, as the paper's step 1.2 does, and else the root that `LZ2` computes.

        The paper prints that limit as ``a < 1e-10``, without the absolute value, which does not reproduce its counts.
        """
        slope_12 = (f1 - f2) / (x1 - x2)
        a = (slope_12 - (f2 - f3) / (x2 - x3)) / (x1 - x3)
        if abs(a) < 1e-10:
            return x2 - f2 / slope_12
        else:
            return LZ2._parabola_root(x1, f1, x2, f2, x3, f3)
