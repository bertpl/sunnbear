"""This module holds a formula of Epperson (2013).

The formula comes from the row with the key ``3.5-8, 3.5-9`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Epperson2013Exercise358(Formula):
    """This formula comes from Epperson (2013).

    The survey writes the source's function as ``7*x - cos(2*pi*x)``; the formula's interval is ``[0, 1]``.

    Newton from several `x0` in `[0, 1]`.
    """

    number = (1, 4, 5, 17)
    name = "Exercise 3.5-8"
    stable_id = "ne7d9qvz"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 7 * x - math.cos(2 * math.pi * x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.3, c=0.0, expected=2.409016994374947),
        FormulaTestCase.value(params={}, x=0.3, c=0.25, expected=-0.6010565162951537),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise358Presentation(FormulaPresentation, formula=Epperson2013Exercise358):
    """This class declares what a reader sees of `Epperson2013Exercise358`."""

    param_presentations = ()
    location_in_publication = "Exercises 3.5-8, 3.5-9"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"7 \tmp{u} - \cos{\left(2 \pi \tmp{u} \right)}"
    interval = "[0, 1]"
    summary = "An increasing function whose slope varies between 0.72 and 13.3, with 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
