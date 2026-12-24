"""This category holds simple polynomials, such as a quintic, and named ones, such as the Legendre polynomials."""

from sunnbear._core.problems.core import FormulaCategory

from . import c01_simple_polynomials, c02_named_polynomials


class Polynomials(FormulaCategory):
    """`Polynomials` is the category of polynomial formulas."""

    number = (2, 1)
    name = "Polynomials"
    description = (
        "Polynomials: a line combined with a power or a sum of powers, a quintic, and the named polynomials, such as "
        "the Chebyshev and Legendre polynomials."
    )
