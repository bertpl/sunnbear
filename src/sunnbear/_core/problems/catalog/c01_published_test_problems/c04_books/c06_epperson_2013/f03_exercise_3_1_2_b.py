"""This module holds a formula of Epperson (2013).

The formula comes from the row with the key ``3.1-2(b)`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Epperson2013Exercise312B(Formula):
    """This formula comes from Epperson (2013).

    The survey writes the source's function as ``log(x) + x``; the formula's interval is ``[1/10, 1]``.

    3.1-2 asks for the root to an accuracy of 0.1 by bisection, by hand.
    """

    number = (1, 4, 6, 3)
    name = "Exercise 3.1-2(b)"
    stable_id = "sgoge2n3"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.log(x) + x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.1, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.37, c=0.0, expected=-0.6242522733438669),
        FormulaTestCase.value(params={}, x=0.37, c=0.225, expected=-1.7860215365615628),
        FormulaTestCase.interval_bounds(params={}, expected=(0.1, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise312BPresentation(FormulaPresentation, formula=Epperson2013Exercise312B):
    """This class declares what a reader sees of `Epperson2013Exercise312B`."""

    param_presentations = ()
    location_in_publication = "Exercise 3.1-2(b)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\ln{\left(\tmp{u} \right)} + \tmp{u}"
    interval = "[0.1, 1]"
    summary = r"An increasing function, steepest at the lower bound, with 1 root, at $\c$ plus the omega constant."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
