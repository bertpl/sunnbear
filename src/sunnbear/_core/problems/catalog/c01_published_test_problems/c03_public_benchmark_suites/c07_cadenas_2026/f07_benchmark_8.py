"""This module holds a formula of Cadenas (2026)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Cadenas2026Benchmark8(Formula):
    """This formula comes from Cadenas (2026).

    The source's function is ``exp(-x) - 0.1``; the formula's interval is ``[2, 3]``.
    """

    number = (1, 3, 7, 7)
    name = "Benchmark 8"
    stable_id = "gglc6zrt"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(-x) - 0.1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (2.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=2.3, c=0.0, expected=0.0002588437228037337),
        FormulaTestCase.value(params={}, x=2.3, c=0.25, expected=0.028734903587804218),
        FormulaTestCase.interval_bounds(params={}, expected=(2.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Cadenas2026Benchmark8Presentation(FormulaPresentation, formula=Cadenas2026Benchmark8):
    """This class declares what a reader sees of `Cadenas2026Benchmark8`."""

    param_presentations = ()
    location_in_publication = "table1.py, benchmark 8"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{-\tmp{u}} - 0.1"
    interval = "[2, 3]"
    summary = "A decreasing, convex function with 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
