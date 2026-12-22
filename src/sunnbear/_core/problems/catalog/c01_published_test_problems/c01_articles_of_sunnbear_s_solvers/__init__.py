"""This category holds the formulas of the articles that introduce sunnbear's solvers, in 1 subcategory per source."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_dowell_jarratt_1971,
    c02_dowell_jarratt_1972,
    c03_anderson_bjorck_1973,
    c04_ridders_1979,
    c05_le_1985a,
    c06_le_1985b,
    c07_alefeld_potra_shi_1995,
    c08_chandrupatla_1997,
    c09_ford_1997,
    c10_stage_2013,
    c11_oliveira_takahashi_2021,
    c12_steffen_et_al_2025,
    c13_ganchovski_et_al_2026,
    c14_gao_2026,
    c15_tomov_ganchovski_2026,
    c16_ellithy_2026,
)


class ArticlesOfSunnbearsSolvers(FormulaCategory):
    """`ArticlesOfSunnbearsSolvers` is subcategory 1.1 of the published test problems."""

    number = (1, 1)
    name = "Articles of sunnbear's solvers"
    description = "The test problems come from articles that introduce a root-finding method that sunnbear implements."
