"""This module holds a formula of Moler (2004).

The formula comes from the row with the key ``Ex. 4.1`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Moler2004Exercise41(Formula):
    """This formula comes from Moler (2004).

    The survey writes the source's function as ``sin(x)``; the formula's interval is ``[1, 4]``.
    """

    number = (1, 4, 3, 9)
    name = "Exercise 4.1"
    stable_id = "ptjzee77"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.sin(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.9, c=0.0, expected=0.9463000876874145),
        FormulaTestCase.value(params={}, x=1.9, c=0.75, expected=0.912763940260521),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Moler2004Exercise41Presentation(FormulaPresentation, formula=Moler2004Exercise41):
    """This class declares what a reader sees of `Moler2004Exercise41`."""

    param_presentations = ()
    location_in_publication = "Exercise 4.1"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\sin{\left(\tmp{u} \right)}"
    interval = "[1, 4]"
    summary = r"The sine, falling through 1 simple root on the interval, at $\x = \pi + \c$."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
