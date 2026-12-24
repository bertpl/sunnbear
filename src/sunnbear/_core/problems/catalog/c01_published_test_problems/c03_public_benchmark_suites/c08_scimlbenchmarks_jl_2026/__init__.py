"""This category holds the formulas of SciMLBenchmarks.jl (2026)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import (
    f01_function_g,
    f02_function_1,
    f03_function_2,
    f04_function_3,
    f05_function_4,
    f06_function_5,
    f07_function_6,
    f08_function_7,
    f09_function_8,
)


class ScimlbenchmarksJl2026(FormulaCategory):
    """`ScimlbenchmarksJl2026` is the category of the formulas of 1 publication."""

    number = (1, 3, 8)
    name = "SciMLBenchmarks.jl (2026)"
    description = "The test problems come from the Interval Rootfinding Test Suite of SciMLBenchmarks.jl."
    publication = PublicationRegistry.publication_of("Gittins26")
