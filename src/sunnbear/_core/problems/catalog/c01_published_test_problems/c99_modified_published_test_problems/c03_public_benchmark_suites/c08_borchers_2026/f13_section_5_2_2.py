"""This module holds formula f1.99.3.8.13, the modified version of the published formula f1.3.8.13.

A change of formula f1.3.8.13 may need a matching change of this module.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ModifiedBorchers2026Section522(Formula):
    """This formula is the modified version of formula f1.3.8.13, from Borchers (2026).

    The survey writes the source's function as ``x*sin(pi*x)``; the published interval is ``[-2, 2]``.

    `findzeros` returns every root in the interval: -2, -1, 0, 1, 2

    The formula changes the interval ``[-2, 2]`` to ``[-2.04, 1.96]``: the interval moves left by 1% of the published
    interval's width, rounded half up to 1 significant digit, so that neither bound is a root.

    ``c`` shifts x by the rule of category 1, with ``c_scale`` the rounded width of the new interval.

    The published test problem does not satisfy the benchmark suite inclusion conditions, because the published
    interval's bounds are the roots -2 and 2, where float64 ``pi`` makes ``f`` slightly negative at both, so that
    ``f(a)`` and ``f(b)`` have the same sign.

    The modification changes what the test problem tests: the source gives ``[-2, 2]`` to ``findzeros``, which returns
    every root in an interval, and a solver on ``[-2.04, 1.96]`` finds 1 of the 4 roots in that interval.
    """

    number = (1, 99, 3, 8, 13)
    name = "Section 5.2.2"
    stable_id = "ehmzl2kh"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x * math.sin(math.pi * x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.04, 1.96)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the modified function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.84, c=0.1, expected=-0.8864267603471567),
        FormulaTestCase.interval_bounds(params={}, expected=(-2.04, 1.96)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ModifiedBorchers2026Section522Presentation(FormulaPresentation, formula=ModifiedBorchers2026Section522):
    """This class declares what a reader sees of `ModifiedBorchers2026Section522`."""

    param_presentations = ()
    location_in_publication = "§5.2.2"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u} \sin{\left(\pi \tmp{u} \right)}"
    interval = "[-2.04, 1.96]"
    summary = r"A function symmetric about its double root at $\x = 10 \c$, with 3 simple roots on the interval."
    notes = (
        (
            "The interval is the published $[-2, 2]$ moved left by 0.04, so that neither bound is a "
            r"root. At the published bounds, the roots $-2$ and 2, float64's value of $\pi$ makes the "
            "function slightly negative, so that the function has the same sign at both."
        ),
        (
            "This changes what the test problem tests: the source finds every root in $[-2, 2]$, and "
            "a solver on the modified interval finds only 1."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
