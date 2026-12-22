"""This module holds a formula of Galdino (2011).

The formula comes from the row with the key ``f3`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Galdino2011FunctionF3(Formula):
    """This formula comes from Galdino (2011).

    The survey writes the source's function as ``(sin(x) - x/4)^3``; the formula's interval is ``[2, 3]``.
    """

    number = (1, 2, 9, 3)
    name = "Function f3"
    stable_id = "dkg7r49z"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (math.sin(x) - x / 4) ** 3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (2.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=2.3, c=0.0, expected=0.004974395881789984),
        FormulaTestCase.value(params={}, x=2.3, c=0.25, expected=0.05267633307479046),
        FormulaTestCase.interval_bounds(params={}, expected=(2.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Galdino2011FunctionF3Presentation(FormulaPresentation, formula=Galdino2011FunctionF3):
    """This class declares what a reader sees of `Galdino2011FunctionF3`."""

    param_presentations = ()
    location_in_publication = "Table IV, f3"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\sin{\left(\tmp{u} \right)} - \frac{\tmp{u}}{4}\right)^{3}"
    interval = "[2, 3]"
    summary = "A function with a triple root, below $10^{-3}$ in magnitude on a band 0.19 wide around that root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
