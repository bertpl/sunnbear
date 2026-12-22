"""This module holds a formula of Epperson (2013).

The formula comes from the row with the key ``3.9-8`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Epperson2013Exercise398(Formula):
    """This formula comes from Epperson (2013).

    The survey writes the source's function as ``2*sin(pi*x) + x``; the formula's interval is ``[1, 2]``.

    By fixed-point iteration.
    """

    number = (1, 4, 6, 20)
    name = "Exercise 3.9-8"
    stable_id = "dekg8jot"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 2 * math.sin(math.pi * x) + x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.3, c=0.0, expected=-0.31803398874989497),
        FormulaTestCase.value(params={}, x=1.3, c=0.25, expected=0.737131069919538),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise398Presentation(FormulaPresentation, formula=Epperson2013Exercise398):
    """This class declares what a reader sees of `Epperson2013Exercise398`."""

    param_presentations = ()
    location_in_publication = "Exercise 3.9-8"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"2 \sin{\left(\pi \tmp{u} \right)} + \tmp{u}"
    interval = "[1, 2]"
    summary = "A function with the same sign at both bounds and 2 simple roots between them, around 1 minimum."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
