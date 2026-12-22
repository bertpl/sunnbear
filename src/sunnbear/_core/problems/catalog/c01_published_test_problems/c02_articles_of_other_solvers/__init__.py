"""This category holds the formulas of the articles that introduce other solvers, in 1 subcategory per source."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_bus_dekker_1975,
    c02_norton_1985,
    c03_alefeld_potra_1992,
    c04_alefeld_potra_shi_1993,
    c05_chen_li_2007,
    c06_parida_gupta_2006,
    c07_naghipoor_ahmadian_soheili_2008,
    c08_gottlieb_thompson_2010,
    c09_galdino_2011,
    c10_zhang_2011,
    c11_suhadolnik_2012,
    c12_sabharwal_2019,
    c13_badr_almotairi_el_ghamry_2021,
    c14_ganchovski_traykov_2023,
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
