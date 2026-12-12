"""This package gathers what a reader sees of a formula and of a test problem into 1 access path.

- `FormulaInspection` is built from a formula, and gives its category, its publication, its parameters, its LaTeX, its
  texts, how it applies ``c``, and its recipes;
- `TestProblemInspection` is built from a calibrated test problem, and gives its formula's inspection, its LaTeX with
  values, its curve shifts per unit of ``c``, its values of ``c`` for the Monte Carlo tuples, and the description of
  its curve;
- `RecipeDescription` holds what a reader sees of 1 recipe, with its `RecipeKind`, and `ParamAxisDescription` of 1 axis
  of a grid recipe.

The inspection classes compute nothing themselves. Each fact comes from the class that owns its data, in the packages
that this package depends on: `sunnbear._core.problems`, `sunnbear._core.function_curve` and
`sunnbear._core.benchmark.protocol`. None of those packages imports this one, so a formula and a test problem have no
member that returns their inspection: a caller builds it, as in ``FormulaInspection(formula)``.
"""

from .formula_inspection import FormulaInspection
from .recipe_description import ParamAxisDescription, RecipeDescription, RecipeKind
from .test_problem_inspection import TestProblemInspection

__all__ = [
    "FormulaInspection",
    "ParamAxisDescription",
    "RecipeDescription",
    "RecipeKind",
    "TestProblemInspection",
]
