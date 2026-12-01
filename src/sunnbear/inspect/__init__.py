"""This package holds the public API for readers who want to see how the benchmark suites are built and what they hold.

A user who benchmarks a solver needs none of this package. Its modules are:

- `pipeline`, which holds `load_benchmark_suites_build_details`, which loads the build details of the shipped benchmark
  suites as a `BenchmarkSuitesBuildDetails`, and the types that the methods of `BenchmarkSuitesBuildDetails` return;
- `problems`, which holds `compute_function_plot_info`, which returns the points of a test problem's curves for a
  plot.
"""

__all__: list[str] = []
