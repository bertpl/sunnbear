"""This category holds formulas defined by a mathematical construction, not designed for a specific behavior."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_recursive_and_self_similar_patterns


class OtherConstructions(FormulaCategory):
    """`OtherConstructions` is the category of formulas that are not designed for a specific behavior."""

    number = (3, 3)
    name = "Other constructions"
    description = (
        "Functions that are defined by a mathematical construction, such as a recursion or a self-similar curve, and "
        "not designed to show a specific behavior."
    )
