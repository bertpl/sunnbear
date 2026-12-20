"""`SuiteDetailedResultsStage` stores the solves of the core solver configs on the largest suite of each series, and
records its number of solves as its parameter."""

from sunnbear._core.benchmark.mc_tuples import MCTuplesSize
from sunnbear._core.benchmark.suites.pipeline.core import PipelineProgressTracker, PipelineStageId
from sunnbear._core.benchmark.suites.pipeline.diversity_features import DiversityFeatureFactory
from sunnbear._core.benchmark.suites.pipeline.stages import SuiteDetailedResultsStage
from sunnbear._core.benchmark.suites.pipeline.state import SuiteDetailedResultsStateAccessor
from sunnbear._core.problems.core import CRange, ProblemId
from sunnbear._core.utils.worker_pool import WorkerPool
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls
from tests.benchmark.suites.pipeline.example_states import build_state_before, record_calls


def test_the_stage_stores_the_solves_of_each_series_largest_suite(isolated_formula_registry, monkeypatch):
    """On 3 candidates, which the example suites `sb-1a` and `sb-2b` hold, the stage stores per series 16 solves per
    core solver config and test problem, in the order of the suite's test problems, and drops no candidate."""
    # --- arrange ----------------------
    for formula_index, root in enumerate((0.1, 0.2, 0.3), start=991):
        define_formula_cls((99, formula_index), lambda x, c, root=root: x - c - root, -1.0, 1.0)
    problem_ids = [ProblemId.from_string(problem_id) for problem_id in ("f99.991", "f99.992", "f99.993")]
    state = build_state_before(
        PipelineStageId.SUITE_DETAILED_RESULTS, problem_ids, c_range=CRange(c_min=-0.5, c_max=0.5)
    )
    calls = record_calls(monkeypatch, SuiteDetailedResultsStateAccessor, "set_suite_detailed_results")
    stage = SuiteDetailedResultsStage(MCTuplesSize.SIZE_16)

    # --- act --------------------------
    state.run_stage(stage, worker_pool=WorkerPool(n_workers=1), progress_tracker=PipelineProgressTracker())

    # --- assert -----------------------
    [(suite_detailed_results,)] = calls
    n_solves_per_test_problem = len(DiversityFeatureFactory().solver_ids) * 16
    assert {
        series_id: results.solve_results["problem_id"].unique(maintain_order=True).to_list()
        for series_id, results in suite_detailed_results.items()
    } == {"sb-a": ["f99.991"], "sb-b": ["f99.992", "f99.993"]}
    assert [len(results.solve_results) for results in suite_detailed_results.values()] == [
        n_solves_per_test_problem,
        2 * n_solves_per_test_problem,
    ]
    assert state.n_remaining_candidates == 3
    assert stage.parameters == {"mc_size": 16}
