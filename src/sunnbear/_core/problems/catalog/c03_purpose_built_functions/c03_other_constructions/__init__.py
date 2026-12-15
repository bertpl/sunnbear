"""This category holds formulas that are built from a construction, not for a behavior of the function."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_recursive_patterns


class OtherConstructions(FormulaCategory):
    """`OtherConstructions` is the category of formulas that are built from a construction, not for a behavior."""

    number = (3, 3)
    name = "Other constructions"
    description = (
        "Functions that are built by a mathematical construction, such as a recursion, without a specific behavior of "
        "the function as the aim."
    )
