"""This package holds the public API for readers who want to see how the benchmark suites are built and what they hold.

A user who benchmarks a solver needs none of this package. Its modules are:

- `pipeline` holds `load_benchmark_suites_build_details`, which loads the build details of the shipped benchmark suites
  as a `BenchmarkSuitesBuildDetails`, and the types that the methods of `BenchmarkSuitesBuildDetails` return;
- `problems` holds `describe_function_curve`, which describes a test problem's curve at 1 value of c, as pieces and
  the breaks between them, and `compute_c_values_of_mc_tuples`, which returns a test problem's value of c for each
  tuple of the shipped Monte Carlo tuple set.
"""

__all__: list[str] = []
