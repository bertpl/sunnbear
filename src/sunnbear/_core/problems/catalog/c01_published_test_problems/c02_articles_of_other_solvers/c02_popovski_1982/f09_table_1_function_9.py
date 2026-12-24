"""This module holds a formula of Popovski (1982)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Popovski1982Table1Function9(Formula):
    """This formula comes from Popovski (1982).

    The source's function is ``exp(x) + x - 20``; the formula's interval is ``[2, 3]``.
    """

    number = (1, 2, 2, 9)
    name = "Table 1, function 9"
    stable_id = "d841vjly"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(x) + x - 20.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (2.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=2.3, c=0.0, expected=-7.725817545185279),
        FormulaTestCase.value(params={}, x=2.3, c=0.25, expected=-10.182098893693228),
        FormulaTestCase.interval_bounds(params={}, expected=(2.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Popovski1982Table1Function9Presentation(FormulaPresentation, formula=Popovski1982Table1Function9):
    """This class declares what a reader sees of `Popovski1982Table1Function9`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 9"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{\tmp{u}} + \tmp{u} - 20"
    interval = "[2, 3]"
    summary = "An increasing, convex function with 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
