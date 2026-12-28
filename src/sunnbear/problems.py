"""This module re-exports the classes of test problems and of the formula catalog that builds them.

- `TestProblem` holds a formula with its parameter values, its interval and the range of its parameter `c` as
  a `CRange`; `ProblemId` identifies a test problem by its formula number and its named parameter values;
- `XFun` is the return type of `TestProblem.build_x_fun`, `f(x)` at a fixed `c`; `XCFun` is the type of
  `TestProblem.xc_fun`, `f(x, c)`;
- `Formula` is the base class of the formulas, each a parametrized `f(x, c)`, and `FormulaCategory` is the base class
  of the categories that group them;
- `FormulaRegistry` finds every formula and category, both the shipped ones and those that a user registers in their
  own code; a user's code registers its formulas and categories under the top-level category numbered
  `USER_DEFINED_FORMULA_CATEGORY_NUMBER`;
- the recipe classes, `ParamRecipe` and its subclasses, list a formula's parameter values; `ParamNotation` writes each
  value as text, and `deduplicate_param_tuples` removes duplicate parameter tuples;
- `ParamTupleValidity` is the result of `Formula.check_param_tuple_validity`; for an invalid parameter tuple, the
  result names the violated condition, a member of an enum that derives from `ParamConditionsEnum`;
- the other names are the types of the fields of the classes named above and of their methods' results, and 2 constants:
  `CANONICAL_DIGITS` and `DEDUP_DIGITS`, the significant digits at which parameter values are rounded and
  deduplicated.

How test problems are built from formulas is described in the docstring of the implementation package,
`sunnbear._core.problems.core`. Importing this module registers the shipped formulas with `FormulaRegistry`.

A user's own formula needs only the names of this module. What a reader sees of a formula, such as its LaTeX, is
declared in a separate class, with the classes of `sunnbear.inspect.presentation`.
"""

from ._core.problems import (
    CANONICAL_DIGITS,
    DEDUP_DIGITS,
    USER_DEFINED_FORMULA_CATEGORY_NUMBER,
    CandidateTestProblem,
    CRange,
    Formula,
    FormulaCategory,
    FormulaRegistry,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamCoupledGrid,
    ParamGrid,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamRounding,
    ParamSubsetGrid,
    ParamTable,
    ParamTupleValidity,
    ProblemId,
    TestProblem,
    XCFun,
    XFun,
    deduplicate_param_tuples,
)

__all__ = [
    "CANONICAL_DIGITS",
    "DEDUP_DIGITS",
    "USER_DEFINED_FORMULA_CATEGORY_NUMBER",
    "CRange",
    "CandidateTestProblem",
    "Formula",
    "FormulaCategory",
    "FormulaRegistry",
    "FormulaTestCase",
    "ParamAxis",
    "ParamConditionsEnum",
    "ParamCoupledGrid",
    "ParamGrid",
    "ParamNotation",
    "ParamProductGrid",
    "ParamRecipe",
    "ParamRounding",
    "ParamSubsetGrid",
    "ParamTable",
    "ParamTupleValidity",
    "ProblemId",
    "TestProblem",
    "XCFun",
    "XFun",
    "deduplicate_param_tuples",
]
