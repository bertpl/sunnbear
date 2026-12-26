"""This category holds the modified versions of the formulas of articles of other solvers."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_bus_dekker_1975,
    c08_naghipoor_ahmadian_soheili_2008,
    c09_gottlieb_thompson_2010,
    c10_galdino_2011,
    c12_suhadolnik_2012,
    c13_sabharwal_2019,
)


class ModifiedArticlesOfOtherSolvers(FormulaCategory):
    """`ModifiedArticlesOfOtherSolvers` is subcategory 1.99.2.

    It holds the modified versions of the formulas of subcategory 1.2.
    """

    number = (1, 99, 2)
    name = "Articles of other solvers"
    description = (
        "The test problems are modified versions of those that come from articles that introduce a "
        "root-finding method that sunnbear does not implement."
    )
