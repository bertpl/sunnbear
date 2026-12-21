"""`BenchmarkSuiteDetailedResults` keeps the columns of `SOLVE_RESULTS_SCHEMA` of a benchmark run's results, refuses
other columns, reads back its files, filters its solves to a suite, and rebuilds a results table from its solves."""

import polars as pl
import pytest

from sunnbear._core.benchmark.aggregation import DERIVED_RESULTS_SCHEMA, add_derived_results
from sunnbear._core.benchmark.runner import BenchmarkRunSettings, BenchmarkTask
from sunnbear._core.benchmark.suites import built_in_loaders
from sunnbear._core.benchmark.suites.benchmark_suite import (
    SOLVE_RESULTS_SCHEMA,
    BenchmarkSuite,
    BenchmarkSuiteDetailedResults,
)
from sunnbear._core.problems.core import CRange, ProblemId
from tests.benchmark.suites.pipeline.example_states import example_problem_ids, example_suite_detailed_results

_EXAMPLE_PROBLEM_IDS = ("f99.801[p1=0.4]", "f99.802[p1=3]")
_C_RANGE = CRange(c_min=-0.1, c_max=0.1)


class _BuildDetailsWithTheRunsCRanges:
    """`_BuildDetailsWithTheRunsCRanges` stands in for the shipped build details, with every c-range `_C_RANGE`."""

    def c_ranges(self) -> dict[ProblemId, CRange]:
        """Return the c-range of each example test problem, as `_benchmark_results` calibrates it."""
        return dict.fromkeys(map(ProblemId.from_string, _EXAMPLE_PROBLEM_IDS), _C_RANGE)


def _benchmark_results() -> pl.DataFrame:
    """Return the results of 2 configs, 16 solves each, on 2 test problems of the example formulas."""
    return pl.concat(
        BenchmarkTask(
            problem_id=problem_id,
            c_range=_C_RANGE,
            solver_ids=("bisection", "illinois"),
            run_settings=BenchmarkRunSettings(mc_size=16, n_bisection_fevals=40, root_seed=1),
        ).run()
        for problem_id in _EXAMPLE_PROBLEM_IDS
    )


def test_the_detailed_results_keep_the_stored_columns_of_the_results():
    """The detailed results of a benchmark run's results hold 1 row per solve, with the columns of
    `SOLVE_RESULTS_SCHEMA`, whose values equal those of the same columns of `add_derived_results(results)`."""
    # --- arrange ----------------------
    results = _benchmark_results()

    # --- act --------------------------
    detailed_results = BenchmarkSuiteDetailedResults.from_results(results)

    # --- assert -----------------------
    assert detailed_results.solve_results.schema == SOLVE_RESULTS_SCHEMA
    assert detailed_results.solve_results.equals(add_derived_results(results).select(list(SOLVE_RESULTS_SCHEMA)))
    assert detailed_results.problem_ids == frozenset(map(ProblemId.from_string, _EXAMPLE_PROBLEM_IDS))


@pytest.mark.parametrize(
    "build_table",
    [
        lambda table: table.drop("solver_flop_cost"),
        lambda table: table.with_columns(pl.col("n_fevals").cast(pl.Int64)),
        lambda table: table.select(reversed(table.columns)),
        lambda table: table.with_columns(pl.lit(1.0).alias("xtol")),
    ],
    ids=["missing_column", "other_type", "other_order", "extra_column"],
)
def test_the_detailed_results_refuse_other_columns(build_table):
    """A table that lacks a column of `SOLVE_RESULTS_SCHEMA`, gives a column another type, orders the columns
    differently, or adds a column is refused."""
    # --- arrange ----------------------
    table = example_suite_detailed_results(example_problem_ids(2)).solve_results

    # --- act / assert -----------------
    with pytest.raises(ValueError, match="need the columns of SOLVE_RESULTS_SCHEMA"):
        BenchmarkSuiteDetailedResults(build_table(table))


def test_the_detailed_results_read_back_from_their_files():
    """The detailed results rebuilt from their files hold the same solves."""
    # --- arrange ----------------------
    detailed_results = BenchmarkSuiteDetailedResults.from_results(_benchmark_results())

    # --- act --------------------------
    read_back = BenchmarkSuiteDetailedResults.from_files(detailed_results.to_files())

    # --- assert -----------------------
    assert read_back.solve_results.equals(detailed_results.solve_results)


def test_filtering_to_a_suite_keeps_the_solves_of_its_test_problems():
    """Filtered to a suite of 2 of its 3 test problems, the detailed results keep the solves of those 2, in the order
    of the rows."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids(3)
    detailed_results = example_suite_detailed_results(problem_ids)
    suite = BenchmarkSuite(series_id="sb-a", name="sb-2a", aliases=(), problem_ids=(problem_ids[2], problem_ids[0]))

    # --- act --------------------------
    filtered = detailed_results.filtered_to(suite)

    # --- assert -----------------------
    assert filtered.solve_results["problem_id"].to_list() == [str(problem_ids[0]), str(problem_ids[2])]


def test_filtering_to_a_suite_with_a_test_problem_without_solves_is_refused():
    """A suite whose test problem has no solves in the detailed results is refused, naming that test problem."""
    # --- arrange ----------------------
    problem_ids = example_problem_ids(2)
    detailed_results = example_suite_detailed_results(problem_ids[:1])
    suite = BenchmarkSuite(series_id="sb-a", name="sb-2a", aliases=(), problem_ids=tuple(problem_ids))

    # --- act / assert -----------------
    with pytest.raises(ValueError, match=r"no solves of 1 test problems of sb-2a, e\.g\. f99\.1\[p=2\]"):
        detailed_results.filtered_to(suite)


def test_the_results_table_restores_the_columns_missing_from_the_detailed_results(monkeypatch):
    """With the test problems calibrated as in `_benchmark_results`, `to_results` returns that function's results
    without ``x_found``, ``status`` and ``wall_time_ns``, adds ``solver_flop_cost``, and keeps the order of the rows."""
    # --- arrange ----------------------
    monkeypatch.setattr(built_in_loaders, "_load_shipped_build_details", _BuildDetailsWithTheRunsCRanges)
    results = _benchmark_results()

    # --- act --------------------------
    results_table = BenchmarkSuiteDetailedResults.from_results(results).to_results()

    # --- assert -----------------------
    expected = add_derived_results(results).drop("x_found", "status", "wall_time_ns")
    assert results_table.equals(expected.select(results_table.columns))
    assert set(expected.columns) - set(results_table.columns) == set(DERIVED_RESULTS_SCHEMA) - {"solver_flop_cost"}
