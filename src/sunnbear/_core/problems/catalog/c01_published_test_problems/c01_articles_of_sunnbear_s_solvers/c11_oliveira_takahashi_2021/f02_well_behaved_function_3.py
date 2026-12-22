"""This module holds a formula of Oliveira, Takahashi (2021).

The formula comes from the row with the key ``1.3`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class OliveiraTakahashi2021WellBehavedFunction3(Formula):
    """This formula comes from Oliveira, Takahashi (2021).

    The survey writes the source's function as ``sin(x) + 1/2``; the formula's interval is ``[-1, 1]``.
    """

    number = (1, 1, 11, 2)
    name = "Well-behaved function 3"
    stable_id = "kznvk0in"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.sin(x) + 1 / 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=0.11058165769134949),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=-0.2833269096274834),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class OliveiraTakahashi2021WellBehavedFunction3Presentation(
    FormulaPresentation, formula=OliveiraTakahashi2021WellBehavedFunction3
):
    """This class declares what a reader sees of `OliveiraTakahashi2021WellBehavedFunction3`."""

    param_presentations = ()
    location_in_publication = "Table 1, well-behaved function 3"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\sin{\left(\tmp{u} \right)} + \frac{1}{2}"
    interval = "[-1, 1]"
    summary = r"A sine with 1 simple root, which lies $\pi/6$ below the inflection point where the sine rises steepest."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
