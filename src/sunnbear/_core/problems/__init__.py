"""This package holds the test-problem layer: the framework in `core`, the shipped formulas in `catalog`.

`function_curve` describes a test problem's curve at 1 value of c; it builds on `core`, and this package does not
import `function_curve`.

Importing this package imports the catalog, so every shipped formula and category is registered with
`FormulaRegistry` (in `core`) as soon as this package is imported.
"""

from . import catalog
from .core import (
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
