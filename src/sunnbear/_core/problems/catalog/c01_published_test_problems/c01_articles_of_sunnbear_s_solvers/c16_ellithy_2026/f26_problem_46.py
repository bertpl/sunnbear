"""This module holds a formula of Ellithy (2026).

The formula comes from the row with the key ``46`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ellithy2026Problem46(Formula):
    """This formula comes from Ellithy (2026).

    The survey writes the source's function as ``x * exp(x/2) - 1.5``; the formula's interval is ``[0.0, 1.0]``.

    The file's note: "Proxy for Financial Option Volatility (Transcendental growth)".
    """

    number = (1, 1, 16, 26)
    name = "Problem 46"
    stable_id = "vsybbof6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x * math.exp(x / 2) - 1.5

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.3, c=0.0, expected=-1.1514497271815152),
        FormulaTestCase.value(params={}, x=0.3, c=0.25, expected=-1.4487342439737785),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem46Presentation(FormulaPresentation, formula=Ellithy2026Problem46):
    """This class declares what a reader sees of `Ellithy2026Problem46`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problem 46"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u} e^{\frac{\tmp{u}}{2}} - 1.5"
    interval = "[0, 1]"
    summary = (
        r"An increasing convex function whose 1 root lies at $\c$ plus twice the value of the Lambert W function at"
        r" 0.75."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
