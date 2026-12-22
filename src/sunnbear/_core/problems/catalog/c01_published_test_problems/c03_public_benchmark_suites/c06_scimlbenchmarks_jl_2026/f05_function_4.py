"""This module holds a formula of SciMLBenchmarks.jl (2026)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class ScimlbenchmarksJl2026Function4(Formula):
    """This formula comes from SciMLBenchmarks.jl (2026).

    The source's function is ``1/(u - 0.5) - 2 - p``, with the parameter ``p = 0.05``; the formula's
    interval is ``[0.6, 2.0]``.
    """

    number = (1, 3, 6, 5)
    name = "Function 4"
    stable_id = "wpyz38y5"
    param_names = ("p",)

    @staticmethod
    def parametrized_fun(x: float, c: float, p: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1 / (x - 0.5) - 2 - p

    def interval_bounds(self, p: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.6, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("p",), rows=((0.05,),), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"p": 0.05}, x=1.02, c=0.0, expected=-0.126923076923077),
        FormulaTestCase.value(params={"p": 0.05}, x=1.02, c=0.35, expected=3.8323529411764694),
        FormulaTestCase.interval_bounds(params={"p": 0.05}, expected=(0.6, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ScimlbenchmarksJl2026Function4Presentation(FormulaPresentation, formula=ScimlbenchmarksJl2026Function4):
    """This class declares what a reader sees of `ScimlbenchmarksJl2026Function4`."""

    param_presentations = (ParamPresentation("p", latex_symbol="p"),)
    location_in_publication = "Section “Extended Test Suite with Challenging Functions”, Function 4"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{1}{\tmp{u} - 0.5} - 2 - \param{p}"
    interval = "[0.6, 2]"
    summary = (
        "A hyperbola with a pole below the lower bound, steepest at that bound, and with 1 root at an x-value 0.49 "
        "larger than the pole's."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
