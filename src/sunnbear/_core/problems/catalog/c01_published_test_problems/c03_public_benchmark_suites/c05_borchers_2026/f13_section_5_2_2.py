"""This module holds a formula of Borchers (2026).

The formula comes from the row with the key ``5.2.2`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Borchers2026Section522(Formula):
    """This formula comes from Borchers (2026).

    The survey writes the source's function as ``x*sin(pi*x)``; the formula's interval is ``[-2, 2]``.

    `findzeros` returns every root in the interval: -2, -1, 0, 1, 2
    """

    number = (1, 3, 5, 13)
    name = "Section 5.2.2"
    stable_id = "g9eclo3v"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x * math.sin(math.pi * x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.8, c=0.0, expected=0.47022820183397845),
        FormulaTestCase.value(params={}, x=-0.8, c=0.1, expected=-1.0580134541264514),
        FormulaTestCase.interval_bounds(params={}, expected=(-2.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Borchers2026Section522Presentation(FormulaPresentation, formula=Borchers2026Section522):
    """This class declares what a reader sees of `Borchers2026Section522`."""

    param_presentations = ()
    location_in_publication = "§5.2.2"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u} \sin{\left(\pi \tmp{u} \right)}"
    interval = "[-2, 2]"
    summary = r"A function symmetric about a double root at $\x = 10 \c$, with simple roots 1 and 2 away on each side."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
