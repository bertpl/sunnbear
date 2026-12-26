"""This category holds the modified versions of the formulas of Naghipoor, Ahmadian, Soheili (2008)."""

from sunnbear._core.problems.core import FormulaCategory

from . import f03_equation_3


class ModifiedNaghipoorAhmadianSoheili2008(FormulaCategory):
    """`ModifiedNaghipoorAhmadianSoheili2008` holds the modified versions of the formulas of 1 publication.

    Its formulas modify those of category 1.2.8, `NaghipoorAhmadianSoheili2008`, and come from the publication of
    `NaghipoorAhmadianSoheili2008`.
    """

    number = (1, 99, 2, 8)
    name = "Naghipoor, Ahmadian, Soheili (2008)"
    description = (
        "The test problems are modified versions of those that come from the article that introduces an "
        "improved regula falsi method for simple zeros."
    )
