"""This category holds the formulas of Le (1985a)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import f01_function_2, f02_function_3


class Le1985a(FormulaCategory):
    """`Le1985a` is the category of the formulas of 1 publication."""

    number = (1, 1, 5)
    name = "Le (1985a)"
    description = "The test problems come from the article that introduces the algorithms LZ1, LZ2 and LZ3."
    publication = PublicationRegistry.publication_of("Le85a")
