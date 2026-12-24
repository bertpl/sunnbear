"""This category holds the formulas of Le (1984)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import f01_table_3_1


class Le1984(FormulaCategory):
    """`Le1984` is the category of the formulas of 1 publication."""

    number = (1, 5, 1)
    name = "Le (1984)"
    description = "The test problem comes from Le's PhD thesis, which describes the algorithms LZ1 to LZ4."
    publication = PublicationRegistry.publication_of("Le84")
