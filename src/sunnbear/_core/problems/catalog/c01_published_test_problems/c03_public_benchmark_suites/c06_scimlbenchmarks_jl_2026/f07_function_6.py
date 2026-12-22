"""This module holds a formula of SciMLBenchmarks.jl (2026).

The formula comes from the row with the key ``6`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ScimlbenchmarksJl2026Function6(Formula):
    """This formula comes from SciMLBenchmarks.jl (2026).

    The survey writes the source's function as ``sin(20*u) + sin(u) + u - p``, with the parameters ``p = 2.0``; the
    formula's interval is ``[-5.0, 5.0]``.

    comment: High oscillation function
    """

    number = (1, 3, 6, 7)
    name = "Function 6"
    stable_id = "a34xp6ve"
    param_names = ("p",)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.sin(20 * x) + math.sin(x) + x - p

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-5.0, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("p",), rows=((2.0,),), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"p": 2.0}, x=-2.0, c=0.0, expected=-5.654410587305031),
        FormulaTestCase.value(params={"p": 2.0}, x=-2.0, c=0.25, expected=-6.416466545935461),
        FormulaTestCase.interval_bounds(params={"p": 2.0}, expected=(-5.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScimlbenchmarksJl2026Function6Presentation(FormulaPresentation, formula=ScimlbenchmarksJl2026Function6):
    """This class declares what a reader sees of `ScimlbenchmarksJl2026Function6`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    location_in_publication = "Section “Extended Test Suite with Challenging Functions”, Function 6"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\sin{\left(20 \tmp{u} \right)} + \sin{\left(\tmp{u} \right)} + \tmp{u} - \param{p}"
    interval = "[-5, 5]"
    summary = "A fast oscillation around an increasing trend, with 11 simple roots, the upper 2 only 0.023 apart."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
