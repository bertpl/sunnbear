"""This module holds a formula of SciMLBenchmarks.jl (2026)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ScimlbenchmarksJl2026Function5(Formula):
    """This formula comes from SciMLBenchmarks.jl (2026).

    The source's function is ``log(u) - u + 2 - p``, with the parameter ``p = 0.05``; the formula's
    interval is ``[0.1, 3.0]``.

    comment: Logarithmic function
    """

    number = (1, 3, 6, 6)
    name = "Function 5"
    stable_id = "zn6c1mbx"
    param_names = ("p",)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.log(x) - x + 2 - p

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.1, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("p",), rows=((0.05,),), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"p": 0.05}, x=0.97, c=0.0, expected=0.9495407925152914),
        FormulaTestCase.value(params={"p": 0.05}, x=0.97, c=0.725, expected=0.29850293156258995),
        FormulaTestCase.interval_bounds(params={"p": 0.05}, expected=(0.1, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScimlbenchmarksJl2026Function5Presentation(FormulaPresentation, formula=ScimlbenchmarksJl2026Function5):
    """This class declares what a reader sees of `ScimlbenchmarksJl2026Function5`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    location_in_publication = "Section “Extended Test Suite with Challenging Functions”, Function 5"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\ln{\left(\tmp{u} \right)} - \tmp{u} + 2 - \param{p}"
    interval = "[0.1, 3]"
    summary = "A logarithm minus a line, with 1 root near the lower bound and a second root just above the upper bound."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
