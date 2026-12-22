"""This category holds the formulas of textbooks, in 1 subcategory per source."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_brent_1973,
    c02_atkinson_1989,
    c03_suli_mayers_2003,
    c04_moler_2004,
    c05_bradie_2006,
    c06_epperson_2013,
    c07_burden_faires_burden_2016,
    c08_chapra_canale_2015,
)


class Textbooks(FormulaCategory):
    """`Textbooks` is subcategory 1.4 of the published test problems."""

    number = (1, 4)
    name = "Textbooks"
    description = (
        "The test problems come from books on numerical analysis, mostly from the examples and exercises of textbooks."
    )
