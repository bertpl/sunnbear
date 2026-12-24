"""This category holds the formulas of roots-fortran (2025)."""

from sunnbear._core.problems.core import FormulaCategory
from sunnbear._core.publications import PublicationRegistry

from . import (
    f01_case_21,
    f02_case_26,
    f03_case_37,
    f04_case_38,
    f05_case_39,
    f06_case_40,
    f07_case_41,
    f08_case_42,
    f09_case_43,
    f10_case_44,
    f11_case_45,
    f12_case_46,
    f13_case_63,
    f14_case_64,
    f15_case_65,
    f16_case_66,
    f17_case_67,
    f18_case_68,
    f19_case_69,
    f20_case_70,
    f21_case_71,
    f22_case_92,
    f23_case_99,
    f24_case_118,
    f25_case_133,
    f26_case_138,
    f27_case_146,
    f28_case_155,
)


class RootsFortran2025(FormulaCategory):
    """`RootsFortran2025` is the category of the formulas of 1 publication."""

    number = (1, 3, 6)
    name = "roots-fortran (2025)"
    description = "The test problems come from the test program of roots-fortran, a Fortran library of root finders."
    publication = PublicationRegistry.publication_of("Williams25")
