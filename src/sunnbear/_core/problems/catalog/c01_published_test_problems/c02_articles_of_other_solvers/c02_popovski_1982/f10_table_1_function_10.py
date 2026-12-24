"""This module holds a formula of Popovski (1982)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Popovski1982Table1Function10(Formula):
    """This formula comes from Popovski (1982).

    The source's function is ``exp(x)*x - 5``; the formula's interval is ``[0, 2]``.
    """

    number = (1, 2, 2, 10)
    name = "Table 1, function 10"
    stable_id = "qguac9zz"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(x) * x - 5.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.6, c=0.0, expected=-3.906728719765695),
        FormulaTestCase.value(params={}, x=0.6, c=0.25, expected=-4.50332635799236),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Popovski1982Table1Function10Presentation(FormulaPresentation, formula=Popovski1982Table1Function10):
    """This class declares what a reader sees of `Popovski1982Table1Function10`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 10"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{\tmp{u}} \tmp{u} - 5"
    interval = "[0, 2]"
    summary = r"The product $\tmp{u} e^{\tmp{u}}$ lowered by 5, with 1 simple root and an increasing slope."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
