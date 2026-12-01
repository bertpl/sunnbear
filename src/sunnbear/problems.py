"""This module re-exports the test problems and the formula catalog that builds them.

- `TestProblem` holds a formula with its parameter values, its interval and the range of its parameter `c`, a
  `CRange`; `ProblemId` identifies a test problem by its formula number and its named parameter values;
- `XFun` is the return type of `TestProblem.build_x_fun`, `f(x)` at a fixed `c`; `XCFun` is the type of
  `TestProblem.xc_fun`, `f(x, c)`;
- `Formula` is the base class of the formulas, each a parametrized `f(x, c)`, and `FormulaCategory` the base class
  of the categories that group them; `FormulaRegistry` finds every formula and category, both the shipped ones and a
  user's own; a user's own formulas go under the top-level category numbered `USER_DEFINED_FORMULA_CATEGORY_NUMBER`;
- the recipe classes, `ParamRecipe` and its subclasses, list a formula's parameter values; `ParamNotation` writes each
  value as text, and `deduplicate_param_tuples` removes duplicate parameter tuples;
- the other names are the types of the fields of these classes and of their methods' results, and 3 constants:
  `CANONICAL_DIGITS` and `DEDUP_DIGITS`, the significant digits at which parameter values are rounded and
  deduplicated, and `PLAIN_MARKER_MACROS`, the KaTeX macros that render `LatexTemplate`'s markers as plain LaTeX.

How test problems are built from formulas is described in the docstring of the implementation package,
`sunnbear._core.problems.core`. Importing this module registers the shipped formulas with `FormulaRegistry`.
"""

from ._core.problems import (
    CANONICAL_DIGITS,
    DEDUP_DIGITS,
    PLAIN_MARKER_MACROS,
    USER_DEFINED_FORMULA_CATEGORY_NUMBER,
    CandidateTestProblem,
    CRange,
    EffectOfC,
    Formula,
    FormulaCategory,
    FormulaParam,
    FormulaPresentation,
    FormulaRegistry,
    FormulaTestCase,
    LatexTemplate,
    ParamAxis,
    ParamCoupledGrid,
    ParamGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTable,
    ProblemId,
    Publication,
    TestProblem,
    XCFun,
    XFun,
    deduplicate_param_tuples,
)

__all__ = [
    "CANONICAL_DIGITS",
    "DEDUP_DIGITS",
    "PLAIN_MARKER_MACROS",
    "USER_DEFINED_FORMULA_CATEGORY_NUMBER",
    "CRange",
    "CandidateTestProblem",
    "EffectOfC",
    "Formula",
    "FormulaCategory",
    "FormulaParam",
    "FormulaPresentation",
    "FormulaRegistry",
    "FormulaTestCase",
    "LatexTemplate",
    "ParamAxis",
    "ParamCoupledGrid",
    "ParamGrid",
    "ParamNotation",
    "ParamProductGrid",
    "ParamRecipe",
    "ParamRounding",
    "ParamSubsetGrid",
    "ParamTable",
    "ProblemId",
    "Publication",
    "TestProblem",
    "XCFun",
    "XFun",
    "deduplicate_param_tuples",
]
