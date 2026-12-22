"""This category holds the modified versions of the formulas of publications that introduce no root-finding method."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_gorgey_et_al_2025


class ModifiedOtherPublications(FormulaCategory):
    """`ModifiedOtherPublications` is subcategory 1.99.5.

    It holds the modified versions of the formulas of subcategory 1.5.
    """

    number = (1, 99, 5)
    name = "Other publications"
    description = (
        "The test problems are modified versions of those that come from publications that introduce "
        "no root-finding method, such as articles that apply or compare known methods."
    )
