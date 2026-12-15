"""This package holds the public API for readers who want to see how the benchmark suites are built and what they hold.

A user who benchmarks a solver needs none of this package. Its modules are:

- `pipeline` holds `load_benchmark_suites_build_details`, which loads the build details of the shipped benchmark suites
  as a `BenchmarkSuitesBuildDetails`, and the types that the methods of `BenchmarkSuitesBuildDetails` return;
- `presentation` holds the classes that declare what a reader sees of a formula: `FormulaPresentation`, which
  declares a formula's math in LaTeX and its texts for a reader, and the classes of its class attributes, such as
  `ParamPresentation` and `EffectOfC`;
- `problems` holds `FormulaInspection`, `TestProblemInspection` and `SharedFunctionInspection`, and the types of their
  results; the 3 classes give what a reader sees of a formula, of a test problem and of a function that several formulas
  share, such as the formula's math in LaTeX and the description of the test problem's curve.
"""

__all__: list[str] = []
