"""This module holds a formula of Roots.jl (2026).

The formula comes from the row with the key ``f2`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class RootsJl2026FunctionF2(Formula):
    """This formula comes from Roots.jl (2026).

    The survey writes the source's function as ``x^5 - x - 1``; the formula's interval is ``[0.5, 5.0]``.

    The source's starting point is `x0 = 1.0`.
    """

    number = (1, 3, 6, 5)
    name = "Function f2"
    stable_id = "gd1pdxdo"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**5 - x - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.5, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.85, c=0.0, expected=18.819986562500006),
        FormulaTestCase.value(params={}, x=1.85, c=0.1125, expected=-1.5246958105468749),
        FormulaTestCase.interval_bounds(params={}, expected=(0.5, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class RootsJl2026FunctionF2Presentation(FormulaPresentation, formula=RootsJl2026FunctionF2):
    """This class declares what a reader sees of `RootsJl2026FunctionF2`."""

    param_presentations = ()
    location_in_publication = "runbenchmarks.jl, f2"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{5} - \tmp{u} - 1"
    interval = "[0.5, 5]"
    summary = (
        "A quintic with 1 real root, nearly flat around a local minimum 0.5 below that root, and steep above the root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
