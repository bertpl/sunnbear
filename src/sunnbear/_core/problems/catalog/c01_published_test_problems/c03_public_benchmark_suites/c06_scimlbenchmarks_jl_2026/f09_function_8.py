"""This module holds a formula of SciMLBenchmarks.jl (2026)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ScimlbenchmarksJl2026Function8(Formula):
    """This formula comes from SciMLBenchmarks.jl (2026).

    The source's function is ``u*sin(1/u) - 0.1 - p``, with the parameter ``p = 0.01``; the formula's
    interval is ``[0.01, 1.0]``.

    comment: Bessel-like function
    """

    number = (1, 3, 6, 9)
    name = "Function 8"
    stable_id = "vt7ephl2"
    param_names = ("p",)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x * math.sin(1 / x) - 0.1 - p

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.01, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("p",), rows=((0.01,),), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"p": 0.01}, x=0.307, c=0.0, expected=-0.14545178597021027),
        FormulaTestCase.value(params={"p": 0.01}, x=0.307, c=0.2475, expected=-0.16299331518211085),
        FormulaTestCase.interval_bounds(params={"p": 0.01}, expected=(0.01, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScimlbenchmarksJl2026Function8Presentation(FormulaPresentation, formula=ScimlbenchmarksJl2026Function8):
    """This class declares what a reader sees of `ScimlbenchmarksJl2026Function8`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    location_in_publication = "Section “Extended Test Suite with Challenging Functions”, Function 8"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u} \sin{\left(\frac{1}{\tmp{u}} \right)} - 0.1 - \param{p}"
    interval = "[0.01, 1]"
    summary = (
        r"An oscillation that speeds up and shrinks toward $\x = \c$, with 3 roots, the lower 2 only 0.018 "
        r"apart."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
