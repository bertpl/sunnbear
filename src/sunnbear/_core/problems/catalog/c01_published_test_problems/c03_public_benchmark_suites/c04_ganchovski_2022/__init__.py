"""This category holds the formulas of Ganchovski (2022)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import (
    f01_function_f24,
    f02_function_f25,
    f03_function_f26,
    f04_function_f27,
    f05_function_f28,
    f06_function_f29,
    f07_function_f31,
    f08_function_f32,
    f09_function_f34,
    f10_function_f35,
    f11_function_f36,
    f12_function_f37,
    f13_function_f38,
    f14_function_f40,
    f15_function_f41,
    f16_function_f42,
    f17_function_f43,
    f18_function_f44,
    f19_function_f45,
    f20_function_f46,
    f21_function_f47,
    f22_function_f49,
    f23_function_f50,
    f24_function_f60,
)


class Ganchovski2022(FormulaCategory):
    """`Ganchovski2022` is the category of the formulas of 1 publication."""

    number = (1, 3, 4)
    name = "Ganchovski (2022)"
    description = (
        "The test problems come from the 2022 version of the collection Root-finding Test Functions. That version "
        "holds 62 functions, and the 2026 version extends it."
    )
    publication = PublicationRegistry.publication_of("Ganchovski22")
