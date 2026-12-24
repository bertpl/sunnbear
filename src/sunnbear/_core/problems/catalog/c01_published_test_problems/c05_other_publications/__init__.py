"""This category holds the formulas of the publications that fit no other subcategory, in 1 subcategory per source."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_le_1984, c02_gorgey_et_al_2025, c03_romadani_2025, c04_ismuniyarto_pinheiro_sokhna_2025


class OtherPublications(FormulaCategory):
    """`OtherPublications` is subcategory 1.5 of the published test problems."""

    number = (1, 5)
    name = "Other publications"
    description = (
        "The test problems come from publications that introduce no root-finding method, such as articles that "
        "apply or compare known methods."
    )
