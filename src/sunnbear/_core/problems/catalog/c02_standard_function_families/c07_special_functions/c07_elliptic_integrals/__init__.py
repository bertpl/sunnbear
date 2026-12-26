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
        r"The incomplete and the complete elliptic integrals of the 1st and the 2nd kind. The incomplete integrals "
        r"always rise, by the same amount over each period $\pi$ of their integrand. As their parameter $m$ approaches "
        r"1, the integral of the 1st kind becomes a staircase with ever steeper steps at the odd multiples of "
        r"$\frac{\pi}{2}$, and the integral of the 2nd kind gets ever flatter there. The complete integrals are "
        r"functions of $m$. The integral of the 1st kind rises to infinity at $m = 1$, as slowly as a logarithm, and "
        r"the integral of the 2nd kind falls to 1 there, with an infinite slope."
    )
