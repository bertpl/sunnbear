"""These tests run the benchmark engine end to end through the public API: Bisection against Regula Falsi on a
polynomial, then a summary per solver.

These tests check that the runner, the correctness check and the aggregation work together, not how well the solvers
perform, so the run uses the smallest Monte Carlo tuple set size and solves in the test process, with no worker
processes. The runner, the correctness check and the aggregation each have their own unit tests.
"""

from pathlib import Path

import polars as pl
import pytest

import sunnbear.problems as problems  # Import the module, so that pytest does not collect the `TestProblem` class.
from sunnbear._core.problems.core import CRange, FormulaRegistry
from sunnbear._core.stats import gpq
from sunnbear.benchmark import (
    DEFAULT_N_BISECTION_FEVALS,
    MAX_FEVALS_FACTOR,
    RESULTS_SCHEMA,
    MCTuplesSize,
    add_derived_results,
    compute_xtol_range,
    is_solution_correct,
    load_results,
    run_benchmark,
    summarize_results,
)
from sunnbear.solvers import SolverConfigRegistry, SolveStatus

SOLVER_IDS = ("bisection", "regula_falsi")


@pytest.fixture(scope="module")
def cubic() -> problems.TestProblem:
    """Return the example cubic, ``x^3 - 0.2 x - c`` on ``[-2, 2]``, calibrated to a range of ``c``."""
    return FormulaRegistry.candidate_from_id("f99.801[p1=0.2]").calibrated(CRange(c_min=-1.0, c_max=1.0))


@pytest.fixture(scope="module")
def run_dir(cubic: problems.TestProblem, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Return the directory of a run of both solvers on the cubic."""
    run_dir = tmp_path_factory.mktemp("run")
    run_benchmark(
        solver_configs=[SolverConfigRegistry.config_from_id(solver_id) for solver_id in SOLVER_IDS],
        problems=[cubic],
        run_dir=run_dir,
        mc_size=MCTuplesSize.SIZE_16,
        n_workers=1,
    )
    return run_dir


def test_the_results_table_has_the_schema_and_1_row_per_solver_and_sample(run_dir, cubic):
    """The results table has the columns of `RESULTS_SCHEMA` and 1 row per solver and sample, solvers in run order."""
    # --- arrange / act ----------------
    results = load_results(run_dir).collect()

    # --- assert -----------------------
    assert dict(results.schema) == RESULTS_SCHEMA
    assert results.height == len(SOLVER_IDS) * MCTuplesSize.SIZE_16
    assert results["solver_id"].unique(maintain_order=True).to_list() == list(SOLVER_IDS)
    assert results["problem_id"].unique().to_list() == [str(cubic.id)]


def test_every_sample_s_xtol_c_and_budget_follow_the_protocol(run_dir, cubic):
    """Every sample's `xtol` lies in the range from `compute_xtol_range` at `DEFAULT_N_BISECTION_FEVALS`, its `c`
    lies in the calibrated c-range, and its `max_fevals` equals the default evaluation budget."""
    # --- arrange ----------------------
    results = load_results(run_dir).collect()

    # --- act --------------------------
    xtol_min, xtol_max = compute_xtol_range(a=cubic.a, b=cubic.b, n_bisection_fevals=DEFAULT_N_BISECTION_FEVALS)

    # --- assert -----------------------
    assert ((results["xtol"] >= xtol_min) & (results["xtol"] < xtol_max)).all()
    assert ((results["c"] >= cubic.c_range.c_min) & (results["c"] <= cubic.c_range.c_max)).all()
    assert results["max_fevals"].unique().to_list() == [MAX_FEVALS_FACTOR * DEFAULT_N_BISECTION_FEVALS]


def test_bisection_spends_exactly_n_bisection_fevals_and_is_correct_on_every_sample(run_dir, cubic):
    """Bisection converges on every sample in exactly `n_bisection_fevals` evaluations, since the `xtol` range is
    derived from that count, and each of bisection's answers, already checked during the run, still passes
    `is_solution_correct` when the check is repeated without `x_candidates`, the x-values at which the solver evaluated
    the function."""
    # --- arrange ----------------------
    results = load_results(run_dir).collect()
    bisection_rows = results.filter(pl.col("solver_id") == "bisection")

    # --- act --------------------------
    is_correct_again_by_row = [
        is_solution_correct(f=cubic.build_x_fun(row["c"]), x_found=row["x_found"], xtol=row["xtol"], seed=0)
        for row in bisection_rows.iter_rows(named=True)
    ]

    # --- assert -----------------------
    assert bisection_rows["status"].unique().to_list() == [SolveStatus.CONVERGED.value]
    assert bisection_rows["is_correct"].all()
    assert bisection_rows["n_fevals"].unique().to_list() == [DEFAULT_N_BISECTION_FEVALS]
    assert all(is_correct_again_by_row)


def test_the_summary_per_solver_follows_from_the_derived_results(run_dir):
    """The summary, computed on a lazy frame from `load_results`, has 1 row per solver in run order, each with the
    solver's converged and correct fractions and its `n_fevals_eff` geometric pseudo-quantile (`gpq`) at level 0.5,
    equal to `gpq` over that solver's `n_fevals_eff` values."""
    # --- arrange ----------------------
    derived_results = add_derived_results(load_results(run_dir))
    n_fevals_eff_by_solver_id = {
        solver_id: derived_results.filter(pl.col("solver_id") == solver_id).collect()["n_fevals_eff"].to_list()
        for solver_id in SOLVER_IDS
    }

    # --- act --------------------------
    summary = summarize_results(derived_results, "solver_id").collect()

    # --- assert -----------------------
    assert summary["solver_id"].to_list() == list(SOLVER_IDS)
    bisection_summary, regula_falsi_summary = summary.rows(named=True)
    assert bisection_summary["converged_fraction"] == 1.0
    assert bisection_summary["correct_fraction"] == 1.0
    assert regula_falsi_summary["correct_fraction"] <= regula_falsi_summary["converged_fraction"]
    assert summary["n_fevals_eff_gpq_50"].to_list() == pytest.approx(
        [gpq(n_fevals_eff_by_solver_id[solver_id], 0.5) for solver_id in SOLVER_IDS]
    )
