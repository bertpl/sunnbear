"""`SuiteDetailedResultsTask` returns the detailed results of each of its candidates, and its solves at
characterization's number of solves are characterization's solves."""

import polars as pl

from sunnbear._core.benchmark.aggregation import add_derived_results
from sunnbear._core.benchmark.protocol import DEFAULT_N_BISECTION_FEVALS, max_fevals_for
from sunnbear._core.benchmark.suites.pipeline.diversity_features import DiversityFeatureFactory
from sunnbear._core.benchmark.suites.pipeline.fidelity import PipelineFidelity
from sunnbear._core.benchmark.suites.pipeline.stages.s3_characterization import (
    CandidateCharacterizationResult,
    CandidateCharacterizationTask,
)
from sunnbear._core.benchmark.suites.pipeline.stages.s5_suite_detailed_results import SuiteDetailedResultsTask
from sunnbear._core.problems.core import CRange, ProblemId
from tests.benchmark.suites.pipeline.example_formulas import define_formula_cls


def test_the_tasks_solves_are_those_of_characterization(isolated_formula_registry):
    """At the fidelity LOW, the task solves each of 2 candidates characterization's number of times per core solver
    config, and the solves' number of incorrect solves and largest ``n_fevals_eff`` per config equal
    characterization's. The candidates are a simple root and
    (x - c - 1/3)^21, whose flat root makes every Illinois solve incorrect."""
    # --- arrange ----------------------
    define_formula_cls((99, 981), lambda x, c: x - c - 1 / 3, -1.0, 1.0)
    define_formula_cls((99, 982), lambda x, c: (x - c - 1 / 3) ** 21, -1.0, 1.0)
    candidates = tuple(
        (ProblemId.from_string(problem_id), CRange(c_min=-0.5, c_max=0.5)) for problem_id in ["f99.981", "f99.982"]
    )
    fidelity = PipelineFidelity.LOW
    task = SuiteDetailedResultsTask(candidates=candidates, mc_size=fidelity.suite_detailed_results_mc_size)

    # --- act --------------------------
    detailed_results_per_candidate = task.run()

    # --- assert -----------------------
    solver_ids = DiversityFeatureFactory().solver_ids
    max_fevals = max_fevals_for(n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)
    characterization_results = CandidateCharacterizationTask(
        candidates=candidates, characterization_settings=fidelity.characterization_settings
    ).run()
    for detailed_results, characterization_result in zip(
        detailed_results_per_candidate, characterization_results, strict=True
    ):
        assert isinstance(characterization_result, CandidateCharacterizationResult)
        assert len(detailed_results.solve_results) == len(solver_ids) * fidelity.suite_detailed_results_mc_size
        summary = (
            add_derived_results(detailed_results.solve_results.with_columns(pl.lit(max_fevals).alias("max_fevals")))
            .group_by("solver_id")
            .agg((~pl.col("is_correct")).sum().alias("n_incorrect"), pl.col("n_fevals_eff").max().alias("max_eff"))
        )
        summary_per_solver_id = {row["solver_id"]: row for row in summary.iter_rows(named=True)}
        assert tuple(summary_per_solver_id[solver_id]["n_incorrect"] for solver_id in solver_ids) == (
            characterization_result.n_incorrect_solves_per_config
        )
        assert tuple(summary_per_solver_id[solver_id]["max_eff"] for solver_id in solver_ids) == (
            characterization_result.max_resulting_n_fevals_eff_per_config
        )
    assert sum(characterization_results[1].n_incorrect_solves_per_config) > 0
