"""This category holds rational functions, which are quotients of polynomials.

The rational functions give behaviors that the polynomials cannot have:

- a pole, next to which a root can lie;
- a limit, to which the function rises or decays slowly over many decades of x.

The category's formulas differ in how ``c`` enters:

- **`SecularEquation` adds ``c`` to the function value.** Its pole at 0 lies left of the interval, and a shift of ``x``
  could move that pole into the interval.
- **`RationalChebyshevFunction` scales ``x`` by a factor that depends on ``c``,** so that the interval can start at 0,
  the lower end of the function's domain, for every ``c``.
- **`SerpentineCurve` and `RungesFunction` shift ``x`` by ``c``,** because they have no pole and are defined for every
  ``x``.
- **`Hyperbola` shifts only its numerator by ``c``,** so that the pole left of the interval stays in place.
"""

from sunnbear._core.problems.core import FormulaCategory

from . import (
    f01_secular_equation,
    f02_rational_chebyshev_function,
    f03_serpentine_curve,
    f04_runges_function,
    f05_hyperbola,
)


class RationalFunctions(FormulaCategory):
    """`RationalFunctions` is the category of quotients of polynomials."""

    number = (2, 2)
    name = "Rational functions"
    description = (
        "Quotients of polynomials. The secular equation has roots that alternate with poles and can lie extremely "
        r"close to them. The roots of the rational Chebyshev function spread over many decades of $\x$. The serpentine "
        "curve rises from a minimum to a maximum and decays slowly on both sides of them. Runge's function is a bell "
        "that decays slowly on both sides, and the hyperbola is a line that levels off, with a pole left of the "
        "interval."
    )
