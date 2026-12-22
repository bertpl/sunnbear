"""This module holds a formula of Suhadolnik (2012).

The formula comes from the row with the key ``7`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Suhadolnik2012Function7(Formula):
    """This formula comes from Suhadolnik (2012).

    The survey writes the source's function as ``(x - 1)*exp(-x)``; the formula's interval is ``[0, 1.5]``.
    """

    number = (1, 2, 11, 4)
    name = "Function 7"
    stable_id = "w9dv69r8"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x - 1) * math.exp(-x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.45, c=0.0, expected=-0.3506954833919753),
        FormulaTestCase.value(params={}, x=0.45, c=0.375, expected=-0.8581627248539114),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Suhadolnik2012Function7Presentation(FormulaPresentation, formula=Suhadolnik2012Function7):
    """This class declares what a reader sees of `Suhadolnik2012Function7`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 7"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u} - 1\right) e^{- \tmp{u}}"
    interval = "[0, 1.5]"
    summary = "A function with 1 simple root, steepest at the lower bound and below 0.14 above that root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
