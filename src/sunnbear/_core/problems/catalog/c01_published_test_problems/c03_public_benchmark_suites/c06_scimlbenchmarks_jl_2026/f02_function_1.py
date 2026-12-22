"""This module holds a formula of SciMLBenchmarks.jl (2026)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ScimlbenchmarksJl2026Function1(Formula):
    """This formula comes from SciMLBenchmarks.jl (2026).

    The source's function is ``(u - 1)*(u - 2)*(u - 3)*(u - 4)*(u - 5) - p``, with the parameter ``p = 0.05``; the
    formula's interval is ``[0.5, 5.5]``.

    comment: Polynomial with multiple roots
    """

    number = (1, 3, 6, 2)
    name = "Function 1"
    stable_id = "kyswggt0"
    param_names = ("p",)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return (x - 1) * (x - 2) * (x - 3) * (x - 4) * (x - 5) - p

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.5, 5.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("p",), rows=((0.05,),), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"p": 0.05}, x=2.0, c=0.0, expected=-0.05),
        FormulaTestCase.value(params={"p": 0.05}, x=2.0, c=0.125, expected=-9.7619140625),
        FormulaTestCase.interval_bounds(params={"p": 0.05}, expected=(0.5, 5.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScimlbenchmarksJl2026Function1Presentation(FormulaPresentation, formula=ScimlbenchmarksJl2026Function1):
    """This class declares what a reader sees of `ScimlbenchmarksJl2026Function1`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    location_in_publication = "Section “Extended Test Suite with Challenging Functions”, Function 1"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = (
        r"\left(\tmp{u} - 1\right) \left(\tmp{u} - 2\right) \left(\tmp{u} - 3\right) \left(\tmp{u} -"
        r" 4\right) \left(\tmp{u} - 5\right) - \param{p}"
    )
    interval = "[0.5, 5.5]"
    summary = (
        r"A quintic with 5 simple roots, each within 0.013 of an integer plus $10 \c$, and much flatter between "
        r"its roots than outside them."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
