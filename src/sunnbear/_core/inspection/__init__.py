"""This package gathers what a reader sees of formulas, test problems and shared functions into 1 access path.

- `FormulaInspection` is built from a formula;
- `TestProblemInspection` is built from a calibrated test problem;
- `SharedFunctionInspection` is built from the presentation of a function that several formulas share;
- `RecipeDescription` holds what a reader sees of 1 recipe, with its `RecipeKind`; `ParamAxisDescription` holds what a
  reader sees of 1 axis of a grid recipe.

The public module `sunnbear.inspect.problems` describes what each inspection gives.

The inspection classes only look up and combine facts. Each fact comes from the class or function that owns its data, in
the packages that this package imports.

None of those packages imports this one, so a formula and a test problem have no member that returns their inspection:
a caller builds it, as in ``FormulaInspection(formula)``.
"""

from .formula_inspection import FormulaInspection
from .recipe_description import ParamAxisDescription, RecipeDescription, RecipeKind
from .shared_function_inspection import SharedFunctionInspection
from .test_problem_inspection import TestProblemInspection

__all__ = [
    "FormulaInspection",
    "ParamAxisDescription",
    "RecipeDescription",
    "RecipeKind",
    "SharedFunctionInspection",
    "TestProblemInspection",
]
