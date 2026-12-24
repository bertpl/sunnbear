"""This category holds the formulas of the articles that introduce sunnbear's solvers, in 1 subcategory per source."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    c01_dowell_jarratt_1971,
    c02_dowell_jarratt_1972,
    c03_anderson_bjorck_1973,
    c04_ridders_1979,
    c05_le_1985a,
    c06_alefeld_potra_shi_1995,
    c07_chandrupatla_1997,
    c08_ford_1997,
    c09_stage_2013,
    c10_oliveira_takahashi_2021,
    c11_steffen_et_al_2025,
    c12_ganchovski_et_al_2026,
    c13_gao_2026,
    c14_tomov_ganchovski_2026,
    c15_ellithy_2026,
)


class ArticlesOfSunnbearsSolvers(FormulaCategory):
    """`ArticlesOfSunnbearsSolvers` is subcategory 1.1 of the published test problems."""

    number = (1, 1)
    name = "Articles of sunnbear's solvers"
    description = "The test problems come from articles that introduce a root-finding method that sunnbear implements."
