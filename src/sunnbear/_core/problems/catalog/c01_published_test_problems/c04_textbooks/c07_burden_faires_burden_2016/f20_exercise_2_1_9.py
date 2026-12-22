"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.1-9`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise219(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``exp(x) - 2 = cos(exp(x) - 2)``; the formula's interval is ``[0.5,
    1.5]``.

    Bisection to `1E-5`, after a sketch of both sides.
    """

    number = (1, 4, 7, 20)
    name = "Exercise 2.1-9"
    stable_id = "imvs63o6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (math.exp(x) - 2) - (math.cos(math.exp(x) - 2))

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.5, 1.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.8, c=0.0, expected=-0.7491323513800876),
        FormulaTestCase.value(params={}, x=0.8, c=0.25, expected=-1.2313804597298508),
        FormulaTestCase.interval_bounds(params={}, expected=(0.5, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise219Presentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise219):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise219`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.1-9"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{\tmp{u}} - 2 - \cos{\left(e^{\tmp{u}} - 2 \right)}"
    interval = "[0.5, 1.5]"
    summary = (
        r"An increasing function with 1 root, at $\c$ plus the logarithm of the sum of 2 and the fixed point of the"
        r" cosine."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
