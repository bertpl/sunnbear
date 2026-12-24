"""This category holds the elliptic integrals."""

from sunnbear._core.problems.core import FormulaCategory

from . import f01_incomplete_elliptic_integral_of_the_first_kind, f02_incomplete_elliptic_integral_of_the_second_kind


class EllipticIntegrals(FormulaCategory):
    """`EllipticIntegrals` is the category of the elliptic integrals."""

    number = (2, 12, 7)
    name = "Elliptic integrals"
    description = (
        r"The incomplete elliptic integrals of the first and the second kind, which always rise and repeat every $\pi$ "
        r"apart from a constant. As their parameter $m$ approaches 1, the integral of the first kind becomes a "
        r"staircase with ever steeper steps at the odd multiples of $\frac{\pi}{2}$, and the integral of the second "
        r"kind gets ever flatter there."
    )
