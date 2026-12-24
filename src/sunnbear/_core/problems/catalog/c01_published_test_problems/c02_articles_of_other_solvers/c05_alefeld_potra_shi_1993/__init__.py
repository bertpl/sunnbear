"""This category holds the formulas of Alefeld, Potra, Shi (1993)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import f01_problem_4, f02_problem_13, f03_problem_14


class AlefeldPotraShi1993(FormulaCategory):
    """`AlefeldPotraShi1993` is the category of the formulas of 1 publication."""

    number = (1, 2, 5)
    name = "Alefeld, Potra, Shi (1993)"
    description = (
        "The test problems come from an article that presents methods for enclosing simple roots of"
        " nonlinear equations."
    )
    publication = PublicationRegistry.publication_of("Alefeld93")
