"""`FunctionEvaluatingChecksTask` runs the checks that evaluate f on a batch of candidates.

These checks run in this order:

- c-range calibration;
- the check of the function values inside the interval, which needs the c-range;
- the linearity check, which needs the c-range too;
- the bisection count check, which needs the c-range too;
- the snuffled diagnostics check, which needs the c-range too.

All these checks run in 1 task, so the worker that compiles a formula for calibration also runs the later checks on
the candidates of that formula in the task. The task runs in a worker process of the pool, or in the calling process.
"""

from dataclasses import dataclass

from sunnbear._core.benchmark.mc_tuples import MCTuples, MCTuplesSize, load_mc_tuples
from sunnbear._core.problems.core import CandidateTestProblem, CRange, FormulaRegistry, ProblemId

from .check2_c_range_calibration import calibrate_c_range
from .check3_function_values_inside_interval import are_function_values_within_limit_inside_interval
from .check4_linearity import exceeds_max_share_of_c_values_with_linear_f
from .check5_bisection_count import is_bisection_count_exact
from .check6_snuffled_diagnostics import find_snuffled_rejection_reason


# ==================================================================================================
#  FunctionEvaluatingChecksTask
# ==================================================================================================
@dataclass(frozen=True)
class FunctionEvaluatingChecksTask:
    """A `FunctionEvaluatingChecksTask` runs the checks that evaluate f on each candidate in `problem_ids`.

    Attributes:
        problem_ids: The ids of the candidates; the task rebuilds each candidate from its id.
    """

    problem_ids: tuple[ProblemId, ...]

    def run(self) -> list[CRange | str]:
        """Return each candidate's c-range, or the reason that a check rejects it, in the order of `problem_ids`.

        Calibration uses the largest size of the shipped tuple set, as `calibrate_c_range` requires.
        """
        mc_tuples = load_mc_tuples(max(MCTuplesSize))
        return [
            self._check_candidate(FormulaRegistry.candidate_from_id(problem_id), mc_tuples=mc_tuples)
            for problem_id in self.problem_ids
        ]

    # --------------------------------------------------------------------------
    #  Helpers
    # --------------------------------------------------------------------------
    @staticmethod
    def _check_candidate(candidate: CandidateTestProblem, *, mc_tuples: MCTuples) -> CRange | str:
        """Return the candidate's c-range, or the reason that 1 of the checks that evaluate f rejects it."""
        c_range = calibrate_c_range(candidate.xc_fun, candidate.a, candidate.b, mc_tuples=mc_tuples)
        if isinstance(c_range, str):
            return c_range
        else:
            problem = candidate.calibrated(c_range)
            if not are_function_values_within_limit_inside_interval(problem):
                return "function_value_not_within_limit_inside_interval"
            elif exceeds_max_share_of_c_values_with_linear_f(problem):
                return "function_linear"
            elif not is_bisection_count_exact(problem):
                return "bisection_count_not_exact"
            elif (snuffled_rejection_reason := find_snuffled_rejection_reason(problem)) is not None:
                return snuffled_rejection_reason
            else:
                return c_range
