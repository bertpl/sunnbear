"""This package holds the benchmark layer.

It holds:

- `mc_tuples`: the (u, v) tuple set that drives every Monte Carlo benchmark run;
- `protocol`: the rules that every solve follows: its tolerances and evaluation budget, its seeds, and
  the check of whether the solver's answer is correct;
- `runner`: `run_benchmark`, which runs the benchmark tasks of a run and writes their results to a run
  directory, and `load_results`, which reads 1 or more runs back as 1 table;
- `aggregation`: `add_derived_results`, which adds derived columns, such as flop costs, to a results table, and
  `summarize_results`, which summarizes a results table per group;
- `suites`, which holds:
  - `BenchmarkSuite` and the series of benchmark suites that sunnbear builds, which this package re-exports;
  - the loaders of the built-in benchmark suites and test problems, which this package re-exports too;
  - the benchmark suite pipeline, the maintainer tooling that builds those suites.

Importing it registers the `mc_tuples` artifact declaration with `ArtifactRegistry`.
"""

from .aggregation import DERIVED_RESULTS_SCHEMA, add_derived_results, summarize_results
from .mc_tuples import MCTuples, MCTuplesEntropyStats, MCTuplesSize, MCTuplesStats, generate_mc_tuples, load_mc_tuples
from .protocol import (
    DEFAULT_N_BISECTION_FEVALS,
    MAX_FEVALS_FACTOR,
    compute_xtol_range,
    is_solution_correct,
    max_benchmarkable_bound_to_width_ratio_for,
    max_fevals_for,
)
from .runner import RESULTS_SCHEMA, load_results, run_benchmark
from .suites.benchmark_suite import (
    BenchmarkSuite,
    BenchmarkSuiteDetailedResults,
    BenchmarkSuiteSeries,
    built_in_benchmark_suite_series,
)
from .suites.built_in_loaders import load_benchmark_suite, load_test_problems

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
