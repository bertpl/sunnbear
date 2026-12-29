"""`SuiteDetailedResultsStage` stores every solve of the core solver configs on the largest suite of each series."""

import polars as pl

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.suites.benchmark_suite import BenchmarkSuiteDetailedResults
from sunnbear._core.benchmark.suites.pipeline.core import PipelineProgressTracker, PipelineStage, PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.state import SuiteDetailedResultsStateAccessor
from sunnbear._core.utils.worker_pool import WorkerPool

from .task import SuiteDetailedResultsTask


# ==================================================================================================
#  SuiteDetailedResultsStage
# ==================================================================================================
class SuiteDetailedResultsStage(PipelineStage[SuiteDetailedResultsStateAccessor]):
    """`SuiteDetailedResultsStage` stores every solve of the core solver configs on the largest suite of each series.

    The suites of a series are nested, so the solves on its largest suite include the solves on every other suite of the
    series.

    The stage runs the solves of a test problem only once, also when the test problem lies in the suites of 2 series,
    and stores per series a
    `BenchmarkSuiteDetailedResults` whose rows follow the order of the suite's test problems. The stage drops no
    candidate.
    """

    stage_id = PipelineStageId.SUITE_DETAILED_RESULTS
    needs_worker_pool = True

    def __init__(self, mc_size: MCTuplesSize) -> None:
        """Create the stage, which solves each test problem `mc_size` times per core solver config."""
        self.mc_size = mc_size

    @property
    def parameters(self) -> dict[str, int]:
        """Return the stage's number of solves per core solver config and test problem."""
        return {"mc_size": int(self.mc_size)}

    def run(
        self,
        state_accessor: SuiteDetailedResultsStateAccessor,
        *,
        worker_pool: WorkerPool,
        progress_tracker: PipelineProgressTracker,
    ) -> None:
        """Solve each series' largest suite in `SuiteDetailedResultsTask` tasks, and store the solves."""
        # --- solve, in the worker pool ----------
        largest_suite_per_series = state_accessor.largest_suite_per_series()
        c_ranges = state_accessor.c_ranges()
        problem_ids = list(
            dict.fromkeys(problem_id for suite in largest_suite_per_series.values() for problem_id in suite.problem_ids)
        )
        results_by_problem_id = self._run_in_formula_batches(
            [(problem_id, c_ranges[problem_id]) for problem_id in problem_ids],
            problem_id_key=lambda candidate: candidate[0],
            build_task=lambda batch: SuiteDetailedResultsTask(candidates=batch, mc_size=int(self.mc_size)),
            worker_pool=worker_pool,
            progress_tracker=progress_tracker,
        )

        # --- 1 table per series -----------------
        state_accessor.set_suite_detailed_results(
            {
                series_id: BenchmarkSuiteDetailedResults(
                    pl.concat([results_by_problem_id[problem_id].solve_results for problem_id in suite.problem_ids])
                )
                for series_id, suite in largest_suite_per_series.items()
            }
        )
