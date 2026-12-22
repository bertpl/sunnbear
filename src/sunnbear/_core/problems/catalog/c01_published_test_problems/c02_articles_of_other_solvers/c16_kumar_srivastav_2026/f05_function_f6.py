"""This module holds a formula of Kumar, Srivastav (2026).

The formula comes from the row with the key ``f6`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class KumarSrivastav2026FunctionF6(Formula):
    """This formula comes from Kumar, Srivastav (2026).

    The survey writes the source's function as ``sin(x) - 0.3``; the formula's interval is ``[0, 2]``.

    Stated root `0.304693...`. The article calls it not monotone on its interval and leaves it out of Tables 4 to 7.
    """

    number = (1, 2, 16, 5)
    name = "Function f6"
    stable_id = "c3at4z5x"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.sin(x) - 0.3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.6, c=0.0, expected=0.2646424733950353),
        FormulaTestCase.value(params={}, x=0.6, c=0.5, expected=-0.20016658335317186),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class KumarSrivastav2026FunctionF6Presentation(FormulaPresentation, formula=KumarSrivastav2026FunctionF6):
    """This class declares what a reader sees of `KumarSrivastav2026FunctionF6`."""

    param_presentations = ()
    location_in_publication = "Table 3, f6"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\sin{\left(\tmp{u} \right)} - 0.3"
    interval = "[0, 2]"
    summary = "A function that rises through 1 simple root to a maximum of 0.7, 1.27 above that root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
