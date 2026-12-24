"""This category holds the modified versions of the formulas of articles of other solvers."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_bus_dekker_1975, c10_galdino_2011, c13_sabharwal_2019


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
