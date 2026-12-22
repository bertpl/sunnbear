"""This module holds a formula of Moler (2004).

The formula comes from the row with the key ``Ex. 4.1#4`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Moler2004Function4(Formula):
    """This formula comes from Moler (2004).

    The survey writes the source's function as ``atan(x) - pi/3``; the formula's interval is ``[0, 5]``.
    """

    number = (1, 4, 3, 12)
    name = "Function 4"
    stable_id = "q70rylm0"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.atan(x) - math.pi / 3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.5, c=0.0, expected=-0.06440382794926867),
        FormulaTestCase.value(params={}, x=1.5, c=0.125, expected=-0.8022188880697336),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Moler2004Function4Presentation(FormulaPresentation, formula=Moler2004Function4):
    """This class declares what a reader sees of `Moler2004Function4`."""

    param_presentations = ()
    location_in_publication = "Exercise 4.1, function 4"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\arctan{\left(\tmp{u} \right)} - \frac{\pi}{3}"
    interval = "[0, 5]"
    summary = (
        r"An arctangent with 1 simple root, at $\x = \sqrt{3} + 10 \c$, and a slope that decreases above that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
