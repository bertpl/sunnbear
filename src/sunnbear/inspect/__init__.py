"""This package holds the public API for readers who want to see how the benchmark suites are built and what they hold.

A concept is never split between this package and the main API: all of its public names are in 1 of the 2.

A user who benchmarks a solver needs none of this package. Its modules are:

- `pipeline` holds `load_benchmark_suites_build_details`, which loads the build details of the shipped benchmark suites
  as a `BenchmarkSuitesBuildDetails`, and the types that the methods of `BenchmarkSuitesBuildDetails` return;
- `presentation` holds the classes that declare what a reader sees of a formula or a solver:
  - `FormulaPresentation`, which declares a formula's math in LaTeX and its texts for a reader, and the classes of its
    class attributes, such as `ParamPresentation` and `EffectOfC`;
  - `SolverPresentation`, which declares a solver's names and citations, with 1 `SolverConfigPresentation` per config;
- `problems` holds `FormulaInspection`, `TestProblemInspection` and `SharedFunctionInspection`, and the types of their
  results; the 3 classes give what a reader sees of a formula, of a test problem and of a function that several formulas
  share, such as the formula's math in LaTeX and the description of the test problem's curve;
- `solvers` holds `SolverConfigInspection`, which gives what a reader sees of a solver config, such as its name and the
  publications that it cites.
"""

__all__: list[str] = []
