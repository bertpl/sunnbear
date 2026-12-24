"""This module holds a formula of Cadenas (2026)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Cadenas2026Benchmark5(Formula):
    """This formula comes from Cadenas (2026).

    The source's function is ``log(x + 1) - 2``; the formula's interval is ``[5, 12]``.
    """

    number = (1, 3, 7, 5)
    name = "Benchmark 5"
    stable_id = "qjl3rmj1"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.log(x + 1) - 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (5.0, 12.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=7.1, c=0.0, expected=0.09186406167839307),
        FormulaTestCase.value(params={}, x=7.1, c=0.125, expected=-0.07575134772586607),
        FormulaTestCase.interval_bounds(params={}, expected=(5.0, 12.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Cadenas2026Benchmark5Presentation(FormulaPresentation, formula=Cadenas2026Benchmark5):
    """This class declares what a reader sees of `Cadenas2026Benchmark5`."""

    param_presentations = ()
    location_in_publication = "table1.py, benchmark 5"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\ln\left(\tmp{u} + 1\right) - 2"
    interval = "[5, 12]"
    summary = "An increasing, concave function with 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
