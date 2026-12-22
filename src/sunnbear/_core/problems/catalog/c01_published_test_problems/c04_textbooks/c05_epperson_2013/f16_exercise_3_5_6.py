"""This module holds a formula of Epperson (2013).

The formula comes from the row with the key ``3.5-6, 3.5-7; 3.11-15, 3.11-16`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Epperson2013Exercise356(Formula):
    """This formula comes from Epperson (2013).

    The survey writes the source's function as ``4*x - cos(x)``; the formula's interval is ``[-2, 2]``.

    Newton (3.5) and secant (3.11) to `1E-8` from any `x0` in `[-2, 2]`; bisection on `[-2, 2]` for comparison.
    """

    number = (1, 4, 5, 16)
    name = "Exercise 3.5-6"
    stable_id = "p0mcujpc"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return 4 * x - math.cos(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.8, c=0.0, expected=-3.8967067093471655),
        FormulaTestCase.value(params={}, x=-0.8, c=0.1, expected=-6.972797905306913),
        FormulaTestCase.interval_bounds(params={}, expected=(-2.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise356Presentation(FormulaPresentation, formula=Epperson2013Exercise356):
    """This class declares what a reader sees of `Epperson2013Exercise356`."""

    param_presentations = ()
    location_in_publication = "Exercises 3.5-6, 3.5-7, 3.11-15, 3.11-16"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"4 \tmp{u} - \cos{\left(\tmp{u} \right)}"
    interval = "[-2, 2]"
    summary = "A function close to a line, with a slope between 3 and 5 everywhere and 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
