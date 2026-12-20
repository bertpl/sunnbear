"""`SuiteDetailedResultsTask` solves each test problem of a batch with the core solver configs, in a worker."""

from dataclasses import dataclass

from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS
from sunnbear._core.benchmark.runner import BenchmarkRunSettings, BenchmarkTask
from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteDetailedResults
from sunnbear._core.benchmark.suites.pipeline.core import PIPELINE_ROOT_SEED
from sunnbear._core.benchmark.suites.pipeline.diversity_features import DiversityFeatureFactory
from sunnbear._core.problems.core import CRange, ProblemId


# ==================================================================================================
#  SuiteDetailedResultsTask
# ==================================================================================================
@dataclass(frozen=True, kw_only=True)
class SuiteDetailedResultsTask:
    """A `SuiteDetailedResultsTask` returns the detailed results of the core solver configs' solves of each candidate.

    The solves run with the run settings of `CandidateCharacterizationTask`: the same core solver configs, bisection's
    count `DEFAULT_N_BISECTION_FEVALS` and the seed `PIPELINE_ROOT_SEED`. With `mc_size` equal to characterization's
    `solver_mc_size`, the task therefore repeats exactly the solves that characterization ran on each candidate.

    The pipeline sets no flop weights, so ``solver_flop_cost`` weighs the flop counts with counted-float's default
    consensus flop weights.

    Attributes:
        candidates: The id and the c-range of each candidate; the task rebuilds each calibrated test problem from them.
        mc_size: The number of solves per core solver config and candidate, 1 of `MCTuplesSize`.
    """

    candidates: tuple[tuple[ProblemId, CRange], ...]
    mc_size: int

    def run(self) -> list[BenchmarkSuiteDetailedResults]:
        """Return the detailed results of each candidate's solves, in the order of `candidates`."""
        run_settings = BenchmarkRunSettings(
            mc_size=self.mc_size, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS, root_seed=PIPELINE_ROOT_SEED
        )
        solver_ids = DiversityFeatureFactory().solver_ids
        return [
            BenchmarkSuiteDetailedResults.from_results(
                BenchmarkTask(
                    problem_id=str(problem_id), c_range=c_range, solver_ids=solver_ids, run_settings=run_settings
                ).run()
            )
            for problem_id, c_range in self.candidates
        ]
