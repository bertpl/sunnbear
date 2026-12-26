"""This category holds the modified versions of the formulas of public benchmark suites."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_gsl_2024,
    c02_burkardt_2016,
    c03_roots_jl_2026,
    c04_ganchovski_2022,
    c05_scipy_2026,
    c06_roots_fortran_2025,
    c07_cadenas_2026,
    c09_ganchovski_2026,
    c10_borchers_2026,
)


class ModifiedPublicBenchmarkSuites(FormulaCategory):
    """`ModifiedPublicBenchmarkSuites` is subcategory 1.99.3.

    It holds the modified versions of the formulas of subcategory 1.3.
    """

    number = (1, 99, 3)
    name = "Public benchmark suites"
    description = (
        "The test problems are modified versions of those that come from public collections of test problems "
        "for root finders, such as the test suites of numerical libraries."
    )
