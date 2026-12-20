"""This package holds the top-level category under which a user registers formulas in their own code.

A user's own categories go under this top-level category too, e.g. a category numbered
``(USER_DEFINED_FORMULA_CATEGORY_NUMBER, 1)``; `UserDefinedFunctions.description` states what the category holds.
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
