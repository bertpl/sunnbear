"""This category holds the modified versions of the formulas of Gottlieb, Thompson (2010)."""

from sunnbear._core.problems.core import FormulaCategory

from . import f03_test_7


class ModifiedGottliebThompson2010(FormulaCategory):
    """`ModifiedGottliebThompson2010` holds the modified versions of the formulas of 1 publication.

    Its formulas modify those of category 1.2.9, `GottliebThompson2010`, and come from the publication of
    `GottliebThompson2010`.
    """

    number = (1, 99, 2, 9)
    name = "Gottlieb, Thompson (2010)"
    description = (
        "The test problems are modified versions of those that come from the article that introduces the "
        "bisected direct quadratic regula falsi method."
    )
