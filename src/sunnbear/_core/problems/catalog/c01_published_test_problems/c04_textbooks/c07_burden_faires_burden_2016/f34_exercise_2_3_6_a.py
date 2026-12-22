"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.3-6(a)`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise236A(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``exp(x) + 2^-x + 2*cos(x) - 6``; the formula's interval is ``[1, 2]``.

    Newton to `1E-5`.
    """

    number = (1, 4, 7, 34)
    name = "Exercise 2.3-6(a)"
    stable_id = "ryuuy77d"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(x) + 2**-x + 2 * math.cos(x) - 6

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.3, c=0.0, expected=-1.389579476953463),
        FormulaTestCase.value(params={}, x=1.3, c=0.25, expected=-1.6642386216909595),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise236APresentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise236A):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise236A`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.3-6(a)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{\tmp{u}} + 2^{- \tmp{u}} + 2 \cos{\left(\tmp{u} \right)} - 6"
    interval = "[1, 2]"
    summary = "A convex, increasing function with 1 simple root, steep above that root and much flatter below it."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
