"""This module holds a formula of SciMLBenchmarks.jl (2026)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ScimlbenchmarksJl2026Function2(Formula):
    """This formula comes from SciMLBenchmarks.jl (2026).

    The source's function is ``sin(u) - 0.5*u - p``, with the parameter ``p = 0.3``; the formula's
    interval is ``[-10.0, 10.0]``.

    comment: Trigonometric with multiple roots
    """

    number = (1, 3, 6, 3)
    name = "Function 2"
    stable_id = "pl337owm"
    param_names = ("p",)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.sin(x) - 0.5 * x - p

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-10.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("p",), rows=((0.3,),), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"p": 0.3}, x=-4.0, c=0.0, expected=2.456802495307928),
        FormulaTestCase.value(params={"p": 0.3}, x=-4.0, c=0.5, expected=3.7878815147582436),
        FormulaTestCase.interval_bounds(params={"p": 0.3}, expected=(-10.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScimlbenchmarksJl2026Function2Presentation(FormulaPresentation, formula=ScimlbenchmarksJl2026Function2):
    """This class declares what a reader sees of `ScimlbenchmarksJl2026Function2`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    location_in_publication = "Section “Extended Test Suite with Challenging Functions”, Function 2"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\sin{\left(\tmp{u} \right)} - 0.5 \tmp{u} - \param{p}"
    interval = "[-10, 10]"
    summary = "A sine minus a line, with 3 roots, the upper 2 on either side of a local maximum only 0.042 above 0."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
