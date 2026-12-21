"""This package gathers what a reader sees of formulas, test problems, shared functions and solver configs.

A consumer, such as a website, reads all of these through this 1 package.

- `FormulaInspection` is built from a formula;
- `TestProblemInspection` is built from a calibrated test problem;
- `SharedFunctionInspection` is built from the presentation of a function that several formulas share;
- `SolverConfigInspection` is built from a solver config, and gives its publications as `CitedPublication`s;
- `RecipeDescription` holds what a reader sees of 1 recipe, with its `RecipeKind`; `ParamAxisDescription` holds what a
  reader sees of 1 axis of a grid recipe.

The public modules `sunnbear.inspect.problems` and `sunnbear.inspect.solvers` describe what each inspection gives.

The inspection classes only look up and combine facts. Each fact comes from the class or function that owns its data, in
the packages that this package imports.

None of those packages imports this one, so a formula, a test problem and a solver config have no member that returns
their inspection: a caller builds it, as in ``FormulaInspection(formula)``.
"""

from .formula_inspection import FormulaInspection
from .recipe_description import ParamAxisDescription, RecipeDescription, RecipeKind
from .shared_function_inspection import SharedFunctionInspection
from .solver_config_inspection import CitedPublication, SolverConfigInspection
from .test_problem_inspection import TestProblemInspection

__all__ = [
    "CitedPublication",
    "FormulaInspection",
    "ParamAxisDescription",
    "RecipeDescription",
    "RecipeKind",
    "SharedFunctionInspection",
    "SolverConfigInspection",
    "TestProblemInspection",
]
