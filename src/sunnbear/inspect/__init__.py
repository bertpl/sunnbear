"""This package holds the public API for readers who want to see how the benchmark suites are built and what they hold.

A user who benchmarks a solver needs none of this package. Its module `pipeline` holds:

- `load_benchmark_suites_build_details`, which loads the build details of the shipped benchmark suites as a
  `BenchmarkSuitesBuildDetails`;
- the types that the methods of `BenchmarkSuitesBuildDetails` return.
"""

__all__: list[str] = []
