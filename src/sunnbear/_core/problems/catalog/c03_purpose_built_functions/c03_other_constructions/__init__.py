"""This category holds formulas defined by a mathematical construction, not designed for a specific behavior."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_recursive_patterns


class OtherConstructions(FormulaCategory):
    """`OtherConstructions` is the category of formulas defined by a mathematical construction, not for a behavior."""

    number = (3, 3)
    name = "Other constructions"
    description = (
        "Functions that are defined by a mathematical construction, such as a recursion, and not designed to show a "
        "specific behavior."
    )
