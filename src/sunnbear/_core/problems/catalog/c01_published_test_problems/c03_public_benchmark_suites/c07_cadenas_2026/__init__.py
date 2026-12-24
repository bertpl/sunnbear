"""This category holds the formulas of Cadenas (2026)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import (
    f01_benchmark_1,
    f02_benchmark_2,
    f03_benchmark_3,
    f04_benchmark_4,
    f05_benchmark_5,
    f06_benchmark_6,
    f07_benchmark_8,
)


class Cadenas2026(FormulaCategory):
    """`Cadenas2026` is the category of the formulas of 1 publication.

    Benchmark n is the n-th entry of the source's list ``BENCHMARKS``.
    """

    number = (1, 3, 7)
    name = "Cadenas (2026)"
    description = (
        "The test problems come from the code of the Bézier shuttle, a method that accelerates Brent's method."
    )
    publication = PublicationRegistry.publication_of("Cadenas26b")
