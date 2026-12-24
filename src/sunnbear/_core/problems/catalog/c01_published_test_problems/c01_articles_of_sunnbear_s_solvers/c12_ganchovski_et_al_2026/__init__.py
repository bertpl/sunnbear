"""This category holds the formulas of Ganchovski et al. (2026)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import (
    f01_figure_1,
    f02_function_f29,
    f03_function_f42,
    f04_function_f75,
    f05_function_f76,
    f06_function_f81,
    f07_function_f89,
    f08_function_f92,
)


class GanchovskiEtAl2026(FormulaCategory):
    """`GanchovskiEtAl2026` is the category of the formulas of 1 publication."""

    number = (1, 1, 12)
    name = "Ganchovski et al. (2026)"
    description = "The test problems come from the article that improves the modified Anderson–Björck method."
    publication = PublicationRegistry.publication_of("Ganchovski26a")
