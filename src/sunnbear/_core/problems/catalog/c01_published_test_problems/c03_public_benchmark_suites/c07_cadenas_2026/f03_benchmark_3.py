"""This module holds a formula of Cadenas (2026)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Cadenas2026Benchmark3(Formula):
    """This formula comes from Cadenas (2026).

    The source's function is ``sin(x) + 0.5*x - 2``; the formula's interval is ``[4, 6]``.
    """

    number = (1, 3, 7, 3)
    name = "Benchmark 3"
    stable_id = "f8xyzrpc"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.sin(x) + 0.5 * x - 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (4.0, 6.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=4.6, c=0.0, expected=-0.6936910036334645),
        FormulaTestCase.value(params={}, x=4.6, c=0.25, expected=-0.7600525775584491),
        FormulaTestCase.interval_bounds(params={}, expected=(4.0, 6.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Cadenas2026Benchmark3Presentation(FormulaPresentation, formula=Cadenas2026Benchmark3):
    """This class declares what a reader sees of `Cadenas2026Benchmark3`."""

    param_presentations = ()
    location_in_publication = "table1.py, benchmark 3"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\sin\left(\tmp{u}\right) + 0.5 \tmp{u} - 2"
    interval = "[4, 6]"
    summary = (
        "A sine plus a straight line, with a local minimum at a distance of 0.19 from the lower bound, and 1 simple "
        "root between that minimum and the upper bound."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
