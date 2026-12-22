"""This category holds the formulas of Burkardt (2016)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import (
    f01_problem_p01,
    f02_problem_p02,
    f03_problem_p03,
    f04_problem_p04,
    f05_problem_p05,
    f06_problem_p06,
    f07_problem_p07,
    f08_problem_p08,
    f09_problem_p09,
    f10_problem_p10,
    f11_problem_p11,
    f12_problem_p12,
    f13_problem_p13,
    f14_problem_p14,
    f15_problem_p15,
    f16_problem_p16,
    f17_problem_p18,
    f18_problem_p19,
)


class Burkardt2016(FormulaCategory):
    """`Burkardt2016` is the category of the formulas of 1 publication.

    The formulas' docstrings name the origin of each interval: ``rang`` is the interval that the source gives as "an
    interval bounding the root", and "starts 1 and 2" are the first 2 of the source's starting points, which the
    source's bracketing solvers take as their interval. "starts 2 and 1" means that the second is the lower bound.
    """

    number = (1, 3, 2)
    name = "Burkardt (2016)"
    description = (
        "The test problems come from TEST_ZERO, John Burkardt's collection of functions for testing"
        " root finders, in its Python version."
    )
    publication = PublicationRegistry.publication_of("Burkardt16")
