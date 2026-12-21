"""These tests assert that `LZ1` reproduces the evaluation counts of Tables 1 to 6 of its paper, when it runs with the
tolerances, the linear interpolation, the stopping criterion and the starting interval of the paper's program."""

from dataclasses import replace

import pytest

from sunnbear.solvers import LZ1, SolveResult
from tests.solvers.paper_problems import PaperProblem
from tests.solvers.paper_problems.le import LeFunctions1To12Problem, ToleranceFunction

from .paper_problems import CRITERION_D, ROWS

# The smallest positive number of the paper's computer, a CDC Cyber 72, is 2^-975.
_CDC_SMALLEST_POSITIVE_NUMBER = 2.0**-975


def test_the_rows_of_tables_1_to_6_name_every_problem_of_the_tables():
    """The rows of Tables 1 to 6 cover every member of `LeFunctions1To12Problem`."""
    # --- assert -----------------------
    assert {problem.name for problem, _ in ROWS} == {member.value.name for member in LeFunctions1To12Problem}


@pytest.mark.parametrize("problem, tolerance_function", ROWS, ids=str)
def test_the_evaluation_counts_of_tables_1_to_6_of_the_paper_are_reproduced(
    problem: PaperProblem, tolerance_function: ToleranceFunction
):
    """On every row of the paper's Tables 1 to 6, `LZ1` with the details of the paper's program takes the published
    count of evaluations, within the row's allowed deviation."""
    # --- act --------------------------
    result = _LZ1WithPaperProgramDetails.solve_with_the_largest_sufficient_eps_y(problem, tolerance_function)

    # --- assert -----------------------
    problem.assert_reproduced_by(result)


def test_the_underflow_of_the_paper_s_computer_explains_the_count_of_x_to_the_power_25():
    """Where ``x^25`` underflows to 0 as on the paper's computer, `LZ1` takes exactly the published 63 evaluations."""
    # --- arrange ----------------------
    problem = LeFunctions1To12Problem.F11_N25.with_n_fevals(63)

    def f_with_cdc_underflow(x: float) -> float:
        """Return ``x^25``, or 0 where the paper's computer cannot represent it."""
        fx = problem.f(x)
        if abs(fx) < _CDC_SMALLEST_POSITIVE_NUMBER:
            return 0.0
        else:
            return fx

    # --- act --------------------------
    result = _LZ1WithPaperProgramDetails.solve_with_the_largest_sufficient_eps_y(
        replace(problem, f=f_with_cdc_underflow), CRITERION_D
    )

    # --- assert -----------------------
    problem.assert_reproduced_by(result)


# ==================================================================================================
#  Helpers
# ==================================================================================================
class _LZ1WithPaperProgramDetails(LZ1):
    """`_LZ1WithPaperProgramDetails` is `LZ1` with the paper's ``delta_0``, linear interpolation, tolerance of a good
    fit and stopping criterion; `solve_as_the_paper_s_program` adds the starting interval of the paper's program."""

    def __init__(self, problem: PaperProblem, *, eps_y: float) -> None:
        """Configure a solve of ``problem`` with the paper's tolerance ``eps_y`` on function values."""
        self._problem = problem
        self._eps_y = eps_y
        self._n_good_fits_in_a_row = 0

    def solve_as_the_paper_s_program(self) -> SolveResult:
        """Solve the problem on the starting interval of the paper's program: ``[a, (a + b)/2]`` where ``f`` has
        opposite signs at its bounds, and ``[a, b]`` otherwise, also where ``f`` is 0 at the midpoint."""
        f, a, b = self._problem.f, self._problem.a, self._problem.b
        midpoint = 0.5 * (a + b)
        if f(a) * f(midpoint) < 0.0:
            b = midpoint
        # The stopping criterion and the tolerances are the paper's, so the solve ignores xtol.
        return self.solve(f, a, b, xtol=1e-14, max_fevals=200)

    @classmethod
    def solve_with_the_largest_sufficient_eps_y(
        cls, problem: PaperProblem, tolerance_function: ToleranceFunction
    ) -> SolveResult:
        """Return the solve with ``eps_y`` set to the largest power of 10 for which the final estimate lies within the
        tolerance of the problem's root, or is an x-value where ``f`` is 0.

        The paper does not state its values of ``eps_y``. It states that its results were chosen such that the final
        estimate lies within the tolerance.
        """
        root = problem.find_root()
        # The exponents run from above the largest |f| of all problems, about 2e30, down to the smallest power of 10
        # that float64 represents.
        for exponent in range(31, -324, -1):
            result = cls(problem, eps_y=10.0**exponent).solve_as_the_paper_s_program()
            if abs(result.x - root) <= tolerance_function(root) or problem.f(result.x) == 0.0:
                return result
        raise AssertionError(f"{problem.name}: no eps_y ends the solve within the tolerance.")

    def _initial_r(self, midpoint: float) -> float:
        """Return the midpoint of the problem's whole interval, also where the solve starts on the first half."""
        return 0.5 * (self._problem.a + self._problem.b)

    @staticmethod
    def _delta_0(u: float, xtol: float) -> float:
        """Return the paper's ``delta_0 = eps*(1 + |u|)``, with ``eps = 1e-14`` as in the paper's runs."""
        return 1e-14 * (1.0 + abs(u))

    def _is_good_fit(self, fw: float, gw: float, f1: float, f2: float, d: float, xtol: float) -> bool:
        """Return whether ``fw`` and ``gw`` differ by at most ``eps_y``, and count the good fits in a row."""
        is_good_fit = abs(fw - gw) <= self._eps_y
        if is_good_fit:
            self._n_good_fits_in_a_row += 1
        else:
            self._n_good_fits_in_a_row = 0
        return is_good_fit

    def _root_if_converged(self, x1: float, f1: float, x2: float, f2: float, xtol_doubled: float) -> float | None:
        """Return ``u``, the interval bound with the smaller ``|f|``, once the paper's step 1.1 ends the solve, or
        ``None`` if the solve continues."""
        if abs(f2) < abs(f1):
            u, fu = x2, f2
        else:
            u, fu = x1, f1
        is_f_small = abs(fu) <= min(self._eps_y, 1e-14)
        is_interval_narrow = abs(x1 - x2) <= 2.0 * self._delta_0(u, 0.0)
        if self._n_good_fits_in_a_row == 3 or is_f_small or is_interval_narrow:
            return u
        else:
            return None

    @staticmethod
    def _parabola_coefficients(
        x1: float, f1: float, x2: float, f2: float, x3: float, f3: float
    ) -> tuple[float, float, float]:
        """Return the coefficients of the line through ``x1`` and ``x2`` where the parabola's quadratic coefficient is
        below 1e-10 in magnitude, as the paper's step 1.2 does, and else the coefficients that `LZ1` computes.

        The paper prints that limit as ``a < 1e-10``, without the absolute value, which would also replace every
        parabola with a negative quadratic coefficient by a line.
        """
        a, b, c = LZ1._parabola_coefficients(x1, f1, x2, f2, x3, f3)
        # The coefficient in terms of x is the one in terms of t, divided by the squared width.
        if abs(a) < 1e-10 * (x1 - x2) ** 2:
            return 0.0, f1 - f2, c
        else:
            return a, b, c
