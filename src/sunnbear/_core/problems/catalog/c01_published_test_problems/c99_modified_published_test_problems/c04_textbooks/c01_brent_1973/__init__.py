"""This category holds the modified versions of the formulas of Brent (1973)."""

from sunnbear._core.problems.core import FormulaCategory

from . import f03_equation_4_1, f05_equation_6_2


class ModifiedBrent1973(FormulaCategory):
    """`ModifiedBrent1973` holds the modified versions of the formulas of 1 publication.

    Its formulas modify those of category 1.4.1, `Brent1973`, and come from the publication of `Brent1973`.
    """

    number = (1, 99, 4, 1)
    name = "Brent (1973)"
    description = (
        "The test problems are modified versions of those that come from the book Algorithms for Minimization "
        "without Derivatives: from chapter 4, which describes Brent's method for finding a root, and from "
        "chapter 5, on minimizing a function."
    )
