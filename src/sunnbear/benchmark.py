"""This module re-exports the benchmark layer's public names: the Monte Carlo (MC) tuples, the runs and their analysis.

A benchmark run solves every test problem with every solver at every (u, v) tuple of the chosen MC tuple set size,
each tuple mapped to a tolerance `xtol` and a value of the test problem's parameter `c`, and stores 1 row per solve.

- `load_mc_tuples(size)` returns the first `size` tuples of the shipped (u, v) tuple set, which every run uses, as an
  `MCTuples`; `generate_mc_tuples` constructs such a tuple set, and rebuilds the shipped set when run on the machine
  that built it, with the arguments that the shipped set's manifest records and the same versions of sunnbear and its
  dependencies;
- `MCTuples.stats()` returns a tuple set's spread statistics as an `MCTuplesStats`, and `MCTuples.entropy_stats()`
  returns statistics of the entropy of the set's u and v values as an `MCTuplesEntropyStats`;
- `run_benchmark` runs the solvers and writes the rows to a run directory, which `load_results` reads back as a
  results table with the columns of `RESULTS_SCHEMA`;
- `compute_xtol_range` returns the range of `xtol` values on which bisection spends exactly a given number of
  function evaluations, and `is_solution_correct` checks whether a root lies within `xtol` of a solver's answer;
- `DEFAULT_N_BISECTION_FEVALS` is the default of `run_benchmark`'s `n_bisection_fevals`, the number of function
  evaluations that bisection spends to reach each solve's `xtol`;
- `max_benchmarkable_bound_to_width_ratio_for(n_bisection_fevals=...)` returns the largest bound-to-width ratio
  ``max(abs(a), abs(b)) / (b - a)`` of an interval that `compute_xtol_range` accepts;
- `max_fevals_for(n_bisection_fevals=...)` returns every solve's evaluation budget, `MAX_FEVALS_FACTOR` times
  `n_bisection_fevals`;
- `BenchmarkSuite` is a named selection of test problems to benchmark solvers on; `built_in_benchmark_suite_series()`
  returns the series of benchmark suites that sunnbear builds, each a `BenchmarkSuiteSeries`;
- `load_benchmark_suite(name_or_alias)` returns a built-in benchmark suite by its name or alias, such as ``sb-128a``
  or ``sb-default``, and `BenchmarkSuite.load_test_problems()` returns that suite's test problems, each with its range
  of `c`, ready for `run_benchmark`;
- `BenchmarkSuite.load_detailed_results()` returns every solve of the core solver configs on a built-in suite as
  `BenchmarkSuiteDetailedResults`, whose `build_results()` gives them as a results table;
- `load_test_problems(problem_ids)` returns the built-in test problems with the given ids, each with its range of `c`;
- `add_derived_results` adds the columns of `DERIVED_RESULTS_SCHEMA` to a results table; these columns hold the metrics
  for comparing solvers, such as flop costs;
- `summarize_results` summarizes a results table per group, e.g. per solver.
"""

from ._core.benchmark import (
    DEFAULT_N_BISECTION_FEVALS,
    DERIVED_RESULTS_SCHEMA,
    MAX_FEVALS_FACTOR,
    RESULTS_SCHEMA,
    BenchmarkSuite,
    BenchmarkSuiteDetailedResults,
    BenchmarkSuiteSeries,
    MCTuples,
    MCTuplesEntropyStats,
    MCTuplesSize,
    MCTuplesStats,
    add_derived_results,
    built_in_benchmark_suite_series,
    compute_xtol_range,
    generate_mc_tuples,
    is_solution_correct,
    load_benchmark_suite,
    load_mc_tuples,
    load_results,
    load_test_problems,
    max_benchmarkable_bound_to_width_ratio_for,
    max_fevals_for,
    run_benchmark,
    summarize_results,
)

__all__ = [
    "DEFAULT_N_BISECTION_FEVALS",
    "DERIVED_RESULTS_SCHEMA",
    "MAX_FEVALS_FACTOR",
    "RESULTS_SCHEMA",
    "BenchmarkSuite",
    "BenchmarkSuiteDetailedResults",
    "BenchmarkSuiteSeries",
    "MCTuples",
    "MCTuplesEntropyStats",
    "MCTuplesSize",
    "MCTuplesStats",
    "add_derived_results",
    "built_in_benchmark_suite_series",
    "compute_xtol_range",
    "generate_mc_tuples",
    "is_solution_correct",
    "load_benchmark_suite",
    "load_mc_tuples",
    "load_results",
    "load_test_problems",
    "max_benchmarkable_bound_to_width_ratio_for",
    "max_fevals_for",
    "run_benchmark",
    "summarize_results",
]
