"""This category holds the modified versions of the formulas of textbooks."""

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


class ModifiedTextbooks(FormulaCategory):
    """`ModifiedTextbooks` is subcategory 1.99.4.

    It holds the modified versions of the formulas of subcategory 1.4.
    """

    number = (1, 99, 4)
    name = "Textbooks"
    description = (
        "The test problems are modified versions of those that come from books on numerical analysis, "
        "mostly from the examples and exercises of textbooks."
    )
