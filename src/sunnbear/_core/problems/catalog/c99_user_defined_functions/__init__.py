"""This package holds the top-level category under which a user registers formulas in their own code.

A user registers these formulas for their own benchmarks; they never become part of sunnbear's catalog or of its
benchmark suites, and sunnbear ships none. A user's own categories go under it too, e.g. a category numbered
``(USER_DEFINED_FORMULA_CATEGORY_NUMBER, 1)``.
"""

from sunnbear._core.problems.core import USER_DEFINED_FORMULA_CATEGORY_NUMBER, FormulaCategory


class UserDefinedFunctions(FormulaCategory):
    """`UserDefinedFunctions` is the top-level category under which a user registers formulas in their own code."""

    number = (USER_DEFINED_FORMULA_CATEGORY_NUMBER,)
    name = "User-defined functions"
    description = (
        "Formulas that a user registers in their own code, for their own benchmarks. They never become part of "
        "sunnbear's catalog or of its benchmark suites, and sunnbear ships none."
    )
