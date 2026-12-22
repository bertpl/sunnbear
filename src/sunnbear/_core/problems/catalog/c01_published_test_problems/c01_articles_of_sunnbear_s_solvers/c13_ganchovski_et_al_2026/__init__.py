"""This category holds the formulas of Ganchovski et al. (2026)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import (
    f01_figure_1,
    f02_function_f24,
    f03_function_f25,
    f04_function_f26,
    f05_function_f27,
    f06_function_f29,
    f07_function_f34,
    f08_function_f35,
    f09_function_f36,
    f10_function_f37,
    f11_function_f38,
    f12_function_f40,
    f13_function_f42,
    f14_function_f43,
    f15_function_f44,
    f16_function_f45,
    f17_function_f46,
    f18_function_f47,
    f19_function_f49,
    f20_function_f75,
    f21_function_f76,
    f22_function_f81,
    f23_function_f89,
    f24_function_f92,
)


class GanchovskiEtAl2026(FormulaCategory):
    """`GanchovskiEtAl2026` is the category of the formulas of 1 publication."""

    number = (1, 1, 13)
    name = "Ganchovski et al. (2026)"
    description = "The test problems come from the article that improves the modified Anderson–Björck method."
    publication = PublicationRegistry.publication_of("Ganchovski26a")
