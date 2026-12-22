"""This module holds a formula of Borchers (2026).

The formula comes from the row with the key ``f1`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Borchers2026FunctionF1(Formula):
    """This formula comes from Borchers (2026).

    The survey writes the source's function as ``x^2*(x^2/3 + sqrt(2)*sin(x)) - sqrt(3)/18``; the formula's interval is
    ``[0, 1.2]``.

    Printed root: `0.3994222917`
    """

    number = (1, 3, 8, 1)
    name = "Function f1"
    stable_id = "y6au36b1"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**2 * (x**2 / 3 + math.sqrt(2) * math.sin(x)) - math.sqrt(3) / 18

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.2)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.36, c=0.0, expected=-0.02606077147589848),
        FormulaTestCase.value(params={}, x=0.36, c=0.3, expected=-0.09591543798455478),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.2)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Borchers2026FunctionF1Presentation(FormulaPresentation, formula=Borchers2026FunctionF1):
    """This class declares what a reader sees of `Borchers2026FunctionF1`."""

    param_presentations = ()
    location_in_publication = "§5.6, f1"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\tmp{u}^{2} \left(\frac{\tmp{u}^{2}}{3} + \sqrt{2} \sin{\left(\tmp{u} \right)}\right) - "
        r"\frac{\sqrt{3}}{18}"
    )
    interval = "[0, 1.2]"
    summary = (
        r"An increasing function with 1 simple root, 0.4 above a stationary inflection at $\x = \c$, around "
        r"which the function is nearly flat."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
