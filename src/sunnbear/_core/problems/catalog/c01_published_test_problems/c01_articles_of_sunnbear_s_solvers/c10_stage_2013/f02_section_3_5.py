"""This module holds a formula of Stage (2013).

The formula comes from the row with the key ``3.5`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Stage2013Section35(Formula):
    """This formula comes from Stage (2013).

    The survey writes the source's function as ``cos(x) - x``; the formula's interval is ``[-10, 10]``.
    """

    number = (1, 1, 10, 2)
    name = "Section 3.5"
    stable_id = "iauufqs4"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.cos(x) - x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-10.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-4.0, c=0.0, expected=3.346356379136388),
        FormulaTestCase.value(params={}, x=-4.0, c=0.5, expected=8.088869738115323),
        FormulaTestCase.interval_bounds(params={}, expected=(-10.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Stage2013Section35Presentation(FormulaPresentation, formula=Stage2013Section35):
    """This class declares what a reader sees of `Stage2013Section35`."""

    param_presentations = ()
    location_in_publication = "§3.5"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\cos{\left(\tmp{u} \right)} - \tmp{u}"
    interval = "[-10, 10]"
    summary = (
        r"A decreasing function with 1 root, at $10 \c$ plus the fixed point of the cosine, and 3 or 4 inflection "
        r"points where the slope is 0."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
