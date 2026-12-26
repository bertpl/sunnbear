"""This category holds the elliptic integrals."""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_incomplete_elliptic_integral_of_the_1st_kind,
    f02_incomplete_elliptic_integral_of_the_2nd_kind,
    f03_complete_elliptic_integral_of_the_1st_kind,
    f04_complete_elliptic_integral_of_the_2nd_kind,
)


class EllipticIntegrals(FormulaCategory):
    """`EllipticIntegrals` is the category of the elliptic integrals."""

    number = (2, 7, 7)
    name = "Elliptic integrals"
    description = (
        r"The incomplete and the complete elliptic integrals of the 1st and the 2nd kind. As their parameter $m$ "
        r"approaches 1, the incomplete integrals get ever steeper steps (1st kind) or ever flatter parts (2nd kind). "
        r"As a function of $m$, the complete integral rises to infinity (1st kind) or falls to 1 (2nd kind) at $m = 1$."
    )
