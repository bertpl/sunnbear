"""This module holds a formula of Bradie (2006).

The formula comes from the row with the key ``2.3-12`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Bradie2006Exercise2312(Formula):
    """This formula comes from Bradie (2006).

    The survey writes the source's function as ``x = (1/2)*cos(x)``; the formula's interval is ``[0, 1]``.

    As 2.3-11.
    """

    number = (1, 4, 4, 26)
    name = "Exercise 2.3-12"
    stable_id = "c6z7k3i6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x) - ((1 / 2) * math.cos(x))

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.3, c=0.0, expected=-0.17766824456280303),
        FormulaTestCase.value(params={}, x=0.3, c=0.25, expected=-0.44937513019748315),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Bradie2006Exercise2312Presentation(FormulaPresentation, formula=Bradie2006Exercise2312):
    """This class declares what a reader sees of `Bradie2006Exercise2312`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.3-12"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u} - \frac{\cos{\left(\tmp{u} \right)}}{2}"
    interval = "[0, 1]"
    summary = "An increasing, slightly convex function with 1 simple root on the interval."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
