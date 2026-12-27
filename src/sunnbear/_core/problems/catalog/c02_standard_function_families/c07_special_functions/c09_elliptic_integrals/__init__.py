"""This category holds the elliptic integrals."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_incomplete_elliptic_integral_of_the_1st_kind,
    f02_incomplete_elliptic_integral_of_the_2nd_kind,
    f03_complete_elliptic_integral_of_the_1st_kind,
    f04_complete_elliptic_integral_of_the_2nd_kind,
    f05_incomplete_elliptic_integral_of_the_3rd_kind,
    f06_complete_elliptic_integral_of_the_3rd_kind,
)


class EllipticIntegrals(FormulaCategory):
    """`EllipticIntegrals` is the category of the elliptic integrals."""

    number = (2, 7, 9)
    name = "Elliptic integrals"
    description = (
        r"The incomplete and the complete elliptic integrals of the 1st, the 2nd and the 3rd kind. As their parameter "
        r"$m$ approaches 1, the incomplete integrals get ever steeper steps (1st and 3rd kind) or ever flatter parts "
        r"(2nd kind). The integrals of the 3rd kind have a further parameter $n$, which makes the steps of the "
        r"incomplete integral steeper still as $n$ approaches 1. As a function of $m$, the complete integral rises to "
        r"infinity (1st and 3rd kind) or falls to 1 (2nd kind) at $m = 1$."
    )
