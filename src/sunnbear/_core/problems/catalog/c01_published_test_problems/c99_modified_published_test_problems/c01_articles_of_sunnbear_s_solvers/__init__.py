"""This category holds the modified versions of the formulas of articles of solvers that sunnbear implements."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c04_ridders_1979,
    c07_alefeld_potra_shi_1995,
    c08_chandrupatla_1997,
    c11_oliveira_takahashi_2021,
    c13_ganchovski_et_al_2026,
    c14_gao_2026,
    c16_ellithy_2026,
)


class ModifiedArticlesOfSunnbearsSolvers(FormulaCategory):
    """`ModifiedArticlesOfSunnbearsSolvers` is subcategory 1.99.1.

    It holds the modified versions of the formulas of subcategory 1.1.
    """

    number = (1, 99, 1)
    name = "Articles of sunnbear's solvers"
    description = (
        "The test problems are modified versions of those that come from articles that introduce a "
        "root-finding method that sunnbear implements."
    )
