"""This category holds the formulas of Dowell, Jarratt (1972)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import f01_table_1, f02_problem_1, f03_problem_2, f04_problem_3


class DowellJarratt1972(FormulaCategory):
    """`DowellJarratt1972` is the category of the formulas of 1 publication."""

    number = (1, 1, 2)
    name = "Dowell, Jarratt (1972)"
    description = (
        "The test problems come from the article that introduces the Pegasus method, a modified regula falsi method."
    )
    publication = PublicationRegistry.publication_of("Dowell72")
