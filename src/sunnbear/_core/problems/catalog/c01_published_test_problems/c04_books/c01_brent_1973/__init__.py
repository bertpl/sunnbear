"""This category holds the formulas of Brent (1973)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import f01_row_1, f02_row_3, f03_equation_4_1, f04_equation_4_2, f05_equation_6_2


class Brent1973(FormulaCategory):
    """`Brent1973` is the category of the formulas of 1 publication."""

    number = (1, 4, 1)
    name = "Brent (1973)"
    description = (
        "The test problems come from the book Algorithms for Minimization without Derivatives: from chapter 4, "
        "which describes Brent's method for finding a root, and from chapter 5, on minimizing a function."
    )
    publication = PublicationRegistry.publication_of("Brent73")
