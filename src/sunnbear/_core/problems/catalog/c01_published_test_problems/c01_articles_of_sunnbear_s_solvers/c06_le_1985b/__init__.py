"""This category holds the formulas of Le (1985b)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import f01_table_i


class Le1985b(FormulaCategory):
    """`Le1985b` is the category of the formulas of 1 publication."""

    number = (1, 1, 6)
    name = "Le (1985b)"
    description = "The test problems come from the article that introduces the algorithm LZ4."
    publication = PublicationRegistry.publication_of("Le85b")
