"""This module holds a formula of Ellithy (2026).

The formula comes from the row with the key ``25`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ellithy2026Problem25(Formula):
    """This formula comes from Ellithy (2026).

    The survey writes the source's function as ``x^2 * abs(sin(x)) - 4.1``; the formula's interval is ``[0, 4]``.
    """

    number = (1, 2, 18, 10)
    name = "Problem 25"
    stable_id = "pkt8olnl"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**2 * abs(math.sin(x)) - 4.1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.2, c=0.0, expected=-2.7578637162071944),
        FormulaTestCase.value(params={}, x=1.2, c=0.1, expected=-4.092053226768198),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem25Presentation(FormulaPresentation, formula=Ellithy2026Problem25):
    """This class declares what a reader sees of `Ellithy2026Problem25`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problem 25"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{2} \left|{\sin{\left(\tmp{u} \right)}}\right| - 4.1"
    interval = "[0, 4]"
    summary = (
        r"A function that rises to a local maximum only 0.15 below 0, falls to a kink at $\x = \pi + 10 \c$, and "
        r"then rises through 1 root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
