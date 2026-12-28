"""This package holds the test-problem layer: `core`, `presentation`, and the shipped formulas in `catalog`.

`core` is the framework that builds test problems from formulas, and `presentation` holds what a reader sees of a
formula; `presentation` depends on `core`, and the catalog on both.

Importing this package imports the catalog, so every shipped formula and category is registered with
`FormulaRegistry` (in `core`), and every shipped formula's presentation with `FormulaPresentationRegistry` (in
`presentation`), as soon as this package is imported.
"""

from . import catalog
from .core import (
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
