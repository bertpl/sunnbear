"""This module holds a formula of SciMLBenchmarks.jl (2026)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ScimlbenchmarksJl2026Function7(Formula):
    """This formula comes from SciMLBenchmarks.jl (2026).

    The source's function is ``u^3 - 2*u^2 + u - p``, with the parameter ``p = 0.025``; the formula's
    interval is ``[-1.0, 2.0]``.

    comment: Function with very flat region
    """

    number = (1, 3, 6, 8)
    name = "Function 7"
    stable_id = "x7um46lc"
    param_names = ("p",)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**3 - 2 * x**2 + x - p

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("p",), rows=((0.025,),), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"p": 0.025}, x=-0.1, c=0.0, expected=-0.14600000000000002),
        FormulaTestCase.value(params={"p": 0.025}, x=-0.1, c=0.75, expected=-2.934125),
        FormulaTestCase.interval_bounds(params={"p": 0.025}, expected=(-1.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScimlbenchmarksJl2026Function7Presentation(FormulaPresentation, formula=ScimlbenchmarksJl2026Function7):
    """This class declares what a reader sees of `ScimlbenchmarksJl2026Function7`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    location_in_publication = "Section “Extended Test Suite with Challenging Functions”, Function 7"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{3} - 2 \tmp{u}^{2} + \tmp{u} - \param{p}"
    interval = "[-1, 2]"
    summary = (
        r"$\tmp{u} (\tmp{u} - 1)^2$ lowered by $\param{p}$, which splits its double root into 2 simple roots 0.32 "
        r"apart, with a third root near $\x = \c$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
