"""This module holds formula f1.99.1.2.4, the modified version of the published formula f1.1.2.4.

A change of formula f1.1.2.4 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedDowellJarratt1972Problem3(Formula):
    """This formula is the modified version of formula f1.1.2.4, from Dowell, Jarratt (1972).

    The survey writes the source's function as ``sum((-1)^n*x^((3*n^2 + n)/2), n = -inf..inf) - 1``; the published
    interval is ``[-0.9999, -0.0001]``.

    The formula sums the terms of ``n`` and ``-n`` together, from ``n = 1`` up, until adding them no longer changes the
    sum in float64, which happens for every x in ``(-1, 1)``; outside ``(-1, 1)``, where the series diverges, the
    formula is NaN.

    Defined for ``-1 < x < 1``. Root ``-0.679334``. Starting values ``x0 = -0.0001``, ``x1 = -0.9999``. The article
    calls it a well-behaved function.

    The formula keeps the published interval, evaluates the published function at x without shifting x, and adds
    ``c`` to the function's value.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because ``b = -0.0001`` lies
    ``1e-4`` from a second root, at ``x = 0``, and ``a = -0.9999`` lies ``1e-4`` from -1: a shift along x by more than
    ``1e-4`` changes the sign of ``f(b)``, or evaluates the series outside ``(-1, 1)``.
    """

    number = (1, 99, 1, 2, 4)
    name = "Problem 3"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x``, and add ``c``."""
        if not -1.0 < x < 1.0:
            # the series diverges outside (-1, 1)
            return math.nan
        else:
            # the term of n = 0 is 1; then the terms of n and -n, from n = 1 up, until adding them no longer
            # changes the sum
            total = 1.0
            n = 1
            while True:
                term = (-1.0) ** n * (x ** ((3 * n * n - n) // 2) + x ** ((3 * n * n + n) // 2))
                if total + term == total:
                    return total - 1.0 + c
                total += term
                n += 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.9999, -0.0001)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.69996, c=0.25, expected=0.20107170142959918),
        FormulaTestCase.value(params={}, x=-0.0001, c=-0.25, expected=-0.24990001),
        FormulaTestCase.interval_bounds(params={}, expected=(-0.9999, -0.0001)),
        FormulaTestCase.value(params={}, x=-1.0, c=0.0, expected=math.nan),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedDowellJarratt1972Problem3Presentation(FormulaPresentation, formula=ModifiedDowellJarratt1972Problem3):
    """This class declares what a reader sees of `ModifiedDowellJarratt1972Problem3`."""

    param_presentations = ()
    location_in_publication = "Problem 3"
    expression = r"\sum_{n=-\infty}^{\infty} (-1)^n \x^{(3n^2 + n)/2} - 1 + \c"
    interval = "[-0.9999, -0.0001]"
    summary = (
        r"The Euler function $\prod_{k \ge 1} (1 - \x^k)$ minus 1, nearly flat next to the lower bound, with 1 "
        r"root."
    )
    notes = (
        (
            r"$\c$ shifts the function along the y-axis, not along x as for the published test "
            "problem, because the published lower bound lies $10^{-4}$ from $-1$, where the series "
            "diverges, and the upper bound lies $10^{-4}$ from a second root at 0."
        ),
        (
            "A shift along x by more than $10^{-4}$ would evaluate the series where it diverges, or "
            "move the root at 0 into the interval."
        ),
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
