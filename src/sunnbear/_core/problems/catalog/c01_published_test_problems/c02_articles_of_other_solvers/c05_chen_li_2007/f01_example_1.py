"""This module holds a formula of Chen, Li (2007).

The formula comes from the row with the key ``1`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ChenLi2007Example1(Formula):
    """This formula comes from Chen, Li (2007).

    The survey writes the source's function as ``log(x)``; the formula's interval is ``[0.5, 5]``.

    The article prints `ln`. `x0 = 5`.
    """

    number = (1, 2, 5, 1)
    name = "Example 1"
    stable_id = "rx8032yd"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.log(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.5, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.85, c=0.0, expected=0.6151856390902335),
        FormulaTestCase.value(params={}, x=1.85, c=0.1125, expected=-0.32158362412746216),
        FormulaTestCase.interval_bounds(params={}, expected=(0.5, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChenLi2007Example1Presentation(FormulaPresentation, formula=ChenLi2007Example1):
    """This class declares what a reader sees of `ChenLi2007Example1`."""

    param_presentations = ()
    location_in_publication = "Example 1"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\ln{\left(\tmp{u} \right)}"
    interval = "[0.5, 5]"
    summary = (
        "The natural logarithm, steepest at the lower bound, with a singularity below that bound and the "
        "logarithm's root at a distance of 1 above the singularity."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
