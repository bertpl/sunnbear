"""This category holds simple polynomial formulas: a line combined with a power or a sum of powers, and a quintic.

Every formula of the category adds ``c`` to the function value, and at ``c = 0`` its values at the bounds of its
interval are the same for every parameter tuple. The calibrated range of ``c`` is therefore the same for all of a
formula's test problems.

The category holds polynomials only: a power function with a fractional or negative exponent is not one, and the
category `PowerFunctions` holds those.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_linear_plus_even_power,
    f02_linear_plus_odd_power,
    f03_linear_plus_sum_of_even_powers,
    f04_linear_plus_sum_of_odd_powers,
    f05_one_sided_linear_plus_power,
    f06_quintic,
)


class SimplePolynomials(FormulaCategory):
    """`SimplePolynomials` is the category of simple polynomial formulas."""

    number = (2, 1, 1)
    name = "Simple polynomials"
    description = r"A line combined with a power or a sum of powers of $\x$, and a quintic."
