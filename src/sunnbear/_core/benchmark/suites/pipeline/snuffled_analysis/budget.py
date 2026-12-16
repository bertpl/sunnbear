"""`SnuffledAnalysisBudget` names a snuffled analysis budget, and runs the analysis at 1 Monte Carlo tuple."""

from collections.abc import Sequence
from enum import Enum

from snuffled import Snuffler

from sunnbear._core.benchmark.protocol import MCSolveSettings, SeedPurpose, derive_seed
from sunnbear._core.benchmark.suites.pipeline.core import PIPELINE_ROOT_SEED
from sunnbear._core.problems.core import TestProblem

from .diagnostic_rules import extract_properties_or_rejection_reason
from .function_evaluation_error import FunctionEvaluationError


# ==================================================================================================
#  SnuffledAnalysisBudget
# ==================================================================================================
class SnuffledAnalysisBudget(Enum):
    """A `SnuffledAnalysisBudget` names a budget of snuffled's analysis of 1 test problem at 1 Monte Carlo tuple.

    A member's value is a tuple of 3 elements, in this order:

    - `n_fun_samples`, the samples of f across the interval;
    - `n_roots`, the largest number of roots analyzed;
    - `n_root_samples`, the samples of f around each root.

    Each stage that runs snuffled has its own members:

    - `MEDIUM` and `HIGH` serve candidate validation, which reads only snuffled's diagnostics and does the same work at
      every fidelity, so they are not the budgets of the `PipelineFidelity` members of the same name;
    - each member that starts with `CHARACTERIZATION_` serves characterization at the fidelity that its name ends with.

    The sample counts of the `CHARACTERIZATION_` members bring the mean of each snuffled property over the Monte Carlo
    tuples as close as possible to the mean that many more samples would give, within the fidelity's run time:

    - `n_fun_samples` grows with the fidelity, because most of the error in those means comes from too few samples
      across the interval;
    - `n_root_samples` is high at every fidelity, because samples around each root cost little time;
    - `n_roots` is low at every fidelity, because it hardly changes the means.

    The build details of the benchmark suites refer to a member by its name, so a member's sample counts must never
    change: other counts need a new member.

    Attributes:
        n_fun_samples: The number of x-values at which snuffled samples f across the interval.
        n_roots: The largest number of roots that snuffled analyzes.
        n_root_samples: The number of x-values at which snuffled samples f around each root that it analyzes,
            counted over both sides of the root; snuffled may round the number to a count that it supports.
    """

    MEDIUM = (2_000, 16, 32)
    HIGH = (8_000, 64, 64)
    CHARACTERIZATION_LOW = (4_000, 16, 256)
    CHARACTERIZATION_MEDIUM = (8_000, 16, 256)
    CHARACTERIZATION_HIGH = (32_000, 16, 256)

    def __init__(self, n_fun_samples: int, n_roots: int, n_root_samples: int) -> None:
        """Store the sample counts of the member's value as the budget's attributes."""
        self.n_fun_samples = n_fun_samples
        self.n_roots = n_roots
        self.n_root_samples = n_root_samples

    def build_snuffler(
        self, problem: TestProblem, *, mc_solve_settings: MCSolveSettings, mc_sample_idx: int
    ) -> Snuffler:
        """Return the analysis of `problem` at this budget, at tuple index `mc_sample_idx` of `mc_solve_settings`.

        The analysis covers f at the tuple's ``c`` over the problem's interval. snuffled's `dx` parameter, the smallest
        distance between 2 x-values at which snuffled samples f, is set to the tuple's `xtol`, because snuffled is
        designed to receive the solver's tolerance as `dx`.

        The analysis's seed derives from `PIPELINE_ROOT_SEED`, the problem's id and `mc_sample_idx`, so the
        analysis is the same in every worker process and whatever order the analyses run in.

        When f raises during the analysis, the analysis raises `FunctionEvaluationError`, with f's exception as its
        cause, so that a caller can tell whether an exception came from f or from snuffled.
        """
        seed = derive_seed(
            root_seed=PIPELINE_ROOT_SEED,
            purpose=SeedPurpose.SNUFFLED_ANALYSIS,
            problem_id=str(problem.id),
            mc_sample_idx=mc_sample_idx,
        )
        x_fun = problem.build_x_fun(float(mc_solve_settings.cs[mc_sample_idx]))

        def evaluate_f(x: float) -> float:
            """Return f at `x`, raising `FunctionEvaluationError` from any exception that f raises."""
            try:
                return x_fun(x)
            except Exception as exc:
                raise FunctionEvaluationError(f"f raised at x = {float(x)!r}") from exc

        return Snuffler(
            evaluate_f,
            problem.a,
            problem.b,
            dx=float(mc_solve_settings.xtols[mc_sample_idx]),
            # snuffled takes a seed that fits in a signed int64, and a derived seed lies in [0, 2**64)
            seed=seed % 2**63,
            n_fun_samples=self.n_fun_samples,
            n_roots=self.n_roots,
            n_root_samples=self.n_root_samples,
        )

    def extract_properties_or_rejection_reason(
        self,
        problem: TestProblem,
        properties: Sequence[str],
        *,
        mc_solve_settings: MCSolveSettings,
        mc_sample_idx: int,
    ) -> dict[str, float] | str:
        """Return `properties` from the analysis that `build_snuffler` builds, or the reason to reject `problem`.

        The rules are those of `extract_properties_or_rejection_reason`, at the `xtol` of tuple `mc_sample_idx`.
        """
        snuffler = self.build_snuffler(problem, mc_solve_settings=mc_solve_settings, mc_sample_idx=mc_sample_idx)
        return extract_properties_or_rejection_reason(
            snuffler, properties, xtol=float(mc_solve_settings.xtols[mc_sample_idx])
        )
