"""This module holds a formula of Bradie (2006).

The formula comes from the row with the key ``2.1-16(c); 2.2-11(c); 2.3-16; 2.4-14(c); 2.5-18(c)`` in the survey of
published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Bradie2006Exercise2116C(Formula):
    """This formula comes from Bradie (2006).

    The survey writes the source's function as ``1.05 - 1.04*x + log(x)``; the formula's interval is `(1, 2)` (2.3-16).

    All real roots to `1E-6` by bisection, false position, Newton and secant. 2.3-16 compares 3 fixed-point iteration
    functions of the reader's choice for its unique zero on `(1, 2)`. 2.6-9 iterates its fixed-point form `x = (1.05 +
    log(x))/1.04`.
    """

    number = (1, 4, 4, 21)
    name = "Exercise 2.1-16(c)"
    stable_id = "rm8s7vzp"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1.05 - 1.04 * x + math.log(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.3, c=0.0, expected=-0.03963573553250896),
        FormulaTestCase.value(params={}, x=1.3, c=0.25, expected=0.006790164169431999),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Bradie2006Exercise2116CPresentation(FormulaPresentation, formula=Bradie2006Exercise2116C):
    """This class declares what a reader sees of `Bradie2006Exercise2116C`."""

    param_presentations = ()
    location_in_publication = "Exercises 2.1-16(c), 2.2-11(c), 2.3-16, 2.4-14(c), 2.5-18(c)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"1.05 - 1.04 \tmp{u} + \ln{\left(\tmp{u} \right)}"
    interval = "[1, 2]"
    summary = "A concave function with 1 simple root on the interval, 0.15 above the function's maximum of only 0.011."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
