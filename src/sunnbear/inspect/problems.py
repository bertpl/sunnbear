"""This module re-exports the classes that give what a reader sees of a formula, a test problem or a shared function.

A caller builds an inspection from a formula, a test problem or a shared function's presentation, as in
``FormulaInspection(formula)``:

- `FormulaInspection` gives, of a formula:
  - its category and its publication;
  - its stable id, an internal id for linking data to the formula, not for display;
  - its parameters, its math in LaTeX and its texts for a reader;
  - how it applies c, as an instance of 1 of the subclasses of `EffectOfC`, which
    `sunnbear.inspect.presentation` exports;
  - its recipes;
- `TestProblemInspection` gives, of a calibrated test problem:
  - its formula's inspection;
  - its math in LaTeX with its parameter values;
  - its curve shifts per unit of c;
  - its values of c for the tuples of the shipped Monte Carlo tuple set;
  - for each bound of its interval, the ratio of f's value at a given c to its value at c = 0; these ratios decide
    its c-range;
  - the description of its curve at 1 value of c;
- `SharedFunctionInspection` gives, of a function that several formulas share, such as the split slope:
  - its presentation, with the KaTeX macro of the command that stands for it in the formulas' LaTeX;
  - the formulas whose math uses it.

  ``SharedFunctionInspection.of_all_shared_functions()`` returns the inspection of every shared function, group by
  group in the order of the members of `SharedFunctionGroup`. A consumer that renders the formulas' LaTeX defines the
  shared functions' KaTeX macros, because the LaTeX keeps their commands.

A formula can be inspected only if it has a presentation, which the classes of `sunnbear.inspect.presentation` declare;
every shipped formula has one. A `CandidateTestProblem` has no c-range, so it has no inspection of its own:
`FormulaInspection(candidate.formula)` gives the LaTeX with values and the curve shifts for
`candidate.id.param_values`.

The other names are the types of the inspections' results:

- `FormulaLatex` holds a formula's math as LaTeX, with its parameters' symbols or with a test problem's values;
- `DefinitionLatex` holds 1 definition of a `FormulaLatex`, and names the shared function that it defines, if any;
- `ParamDescription` holds what a reader sees of 1 parameter;
- `SharedFunctionPresentation` holds what a reader sees of 1 shared function, including the `SharedFunctionGroup` that
  the function is listed under, whose value is the group's name for a reader;
- `RecipeDescription` holds what a reader sees of 1 recipe, with its `RecipeKind`; `ParamAxisDescription` holds what a
  reader sees of 1 axis of a grid recipe;
- `CurveShiftsPerUnitOfC` holds how far a test problem's curve moves per unit of c, along each axis;
- `EndpointValueRatios` holds, for each bound of a test problem's interval, the ratio of f's value at 1 value of c to
  its value at c = 0;
- `FunctionCurveDescription` holds a curve's pieces, the breaks between them, and its roots;
- a piece is a `FiniteFunctionCurvePiece`, which holds points, or a `NonFiniteFunctionCurvePiece`, which holds a
  stretch where f has no finite value; `FunctionCurvePiece` is the type of either, and the field `kind` of each piece,
  a `FunctionCurvePieceKind`, tells the 2 classes apart;
- a `FunctionCurveBreak` holds a point between 2 consecutive finite pieces where f is discontinuous, with its
  `FunctionCurveBreakKind`.
"""

from sunnbear._core.benchmark.suites.pipeline import EndpointValueRatios
from sunnbear._core.function_curve import (
    FiniteFunctionCurvePiece,
    FunctionCurveBreak,
    FunctionCurveBreakKind,
    FunctionCurveDescription,
    FunctionCurvePiece,
    FunctionCurvePieceKind,
    NonFiniteFunctionCurvePiece,
)
from sunnbear._core.inspection import (
    FormulaInspection,
    ParamAxisDescription,
    RecipeDescription,
    RecipeKind,
    SharedFunctionInspection,
    TestProblemInspection,
)
from sunnbear._core.problems.presentation import (
    CurveShiftsPerUnitOfC,
    DefinitionLatex,
    FormulaLatex,
    ParamDescription,
    SharedFunctionGroup,
    SharedFunctionPresentation,
)

__all__ = [
    "CurveShiftsPerUnitOfC",
    "DefinitionLatex",
    "EndpointValueRatios",
    "FiniteFunctionCurvePiece",
    "FormulaInspection",
    "FormulaLatex",
    "FunctionCurveBreak",
    "FunctionCurveBreakKind",
    "FunctionCurveDescription",
    "FunctionCurvePiece",
    "FunctionCurvePieceKind",
    "NonFiniteFunctionCurvePiece",
    "ParamAxisDescription",
    "ParamDescription",
    "RecipeDescription",
    "RecipeKind",
    "SharedFunctionGroup",
    "SharedFunctionInspection",
    "SharedFunctionPresentation",
    "TestProblemInspection",
]
