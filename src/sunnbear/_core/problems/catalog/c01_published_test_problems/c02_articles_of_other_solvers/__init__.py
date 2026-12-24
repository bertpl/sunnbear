"""This category holds the formulas of the articles that introduce other solvers, in 1 subcategory per source."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_bus_dekker_1975,
    c02_popovski_1982,
    c03_norton_1985,
    c04_alefeld_potra_1992,
    c05_alefeld_potra_shi_1993,
    c06_chen_li_2007,
    c07_parida_gupta_2006,
    c08_naghipoor_ahmadian_soheili_2008,
    c09_gottlieb_thompson_2010,
    c10_galdino_2011,
    c11_zhang_2011,
    c12_suhadolnik_2012,
    c13_sabharwal_2019,
    c14_badr_almotairi_el_ghamry_2021,
    c15_foo_tan_2025,
    c16_kumar_srivastav_2026,
    c17_li_et_al_2026,
)


class ArticlesOfOtherSolvers(FormulaCategory):
    """`ArticlesOfOtherSolvers` is subcategory 1.2 of the published test problems."""

    number = (1, 2)
    name = "Articles of other solvers"
    description = (
        "The test problems come from articles that introduce a root-finding method that sunnbear does not implement."
    )
