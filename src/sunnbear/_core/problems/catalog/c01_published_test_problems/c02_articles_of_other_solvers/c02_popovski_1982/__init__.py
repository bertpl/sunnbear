"""This category holds the formulas of Popovski (1982)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import (
    f01_table_1_function_1,
    f02_table_1_function_2,
    f03_table_1_function_3,
    f04_table_1_function_4,
    f05_table_1_function_5,
    f06_table_1_function_6,
    f07_table_1_function_7,
    f08_table_1_function_8,
    f09_table_1_function_9,
    f10_table_1_function_10,
    f11_table_1_function_11,
    f12_table_1_function_12,
)


class Popovski1982(FormulaCategory):
    """`Popovski1982` is the category of the formulas of 1 publication.

    Table 1 of the source does not number its functions; function n is the n-th function in that table.
    """

    number = (1, 2, 2)
    name = "Popovski (1982)"
    description = (
        "The test problems come from the article that introduces a modification of King's method F for finding a "
        "bracketed root."
    )
    publication = PublicationRegistry.publication_of("Popovski82")
