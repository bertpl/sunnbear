"""This module holds a formula of Cadenas (2026)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Cadenas2026Benchmark1(Formula):
    """This formula comes from Cadenas (2026).

    The source's function is ``exp(-x + 11) - 2``; the formula's interval is ``[9, 17]``.
    """

    number = (1, 3, 7, 1)
    name = "Benchmark 1"
    stable_id = "vewve5bi"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.exp(-x + 11) - 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (9.0, 17.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=11.4, c=0.0, expected=-1.3296799539643607),
        FormulaTestCase.value(params={}, x=11.4, c=0.125, expected=0.3396468519259909),
        FormulaTestCase.interval_bounds(params={}, expected=(9.0, 17.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Cadenas2026Benchmark1Presentation(FormulaPresentation, formula=Cadenas2026Benchmark1):
    """This class declares what a reader sees of `Cadenas2026Benchmark1`."""

    param_presentations = ()
    location_in_publication = "table1.py, benchmark 1"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"e^{-\tmp{u} + 11} - 2"
    interval = "[9, 17]"
    summary = "A decreasing, convex function with 1 simple root, nearly flat at a value of $-2$ toward the upper bound."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
