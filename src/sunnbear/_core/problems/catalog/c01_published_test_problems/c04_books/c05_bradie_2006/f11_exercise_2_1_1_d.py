"""This module holds a formula of Bradie (2006).

The formula comes from the row with the key ``2.1-1(d); 2.2-1(d); 2.4-1(d); 2.5-1(d)`` in the survey of published test
problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Bradie2006Exercise211D(Formula):
    """This formula comes from Bradie (2006).

    The survey writes the source's function as ``cos(x) - x``; the formula's interval is ``(0, 1)``.

    As 2.1-1(a). Its root is the fixed point of `x = cos(x)` (2.3-5).
    """

    number = (1, 4, 5, 11)
    name = "Exercise 2.1-1(d)"
    stable_id = "g9wzogpl"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.cos(x) - x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.3, c=0.0, expected=0.655336489125606),
        FormulaTestCase.value(params={}, x=0.3, c=0.25, expected=0.9487502603949662),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Bradie2006Exercise211DPresentation(FormulaPresentation, formula=Bradie2006Exercise211D):
    """This class declares what a reader sees of `Bradie2006Exercise211D`."""

    param_presentations = ()
    location_in_publication = "Exercises 2.1-1(d), 2.2-1(d), 2.4-1(d), 2.5-1(d)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\cos{\left(\tmp{u} \right)} - \tmp{u}"
    interval = "[0, 1]"
    summary = r"A decreasing function with 1 root, at $\c$ plus the fixed point of the cosine."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
