"""This module holds a formula of Ganchovski (2022)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ganchovski2022FunctionF32(Formula):
    """This formula comes from Ganchovski (2022).

    The source's function is ``4 - tan(x)``; the formula's interval is ``[0, 1.5]``.
    """

    number = (1, 3, 4, 8)
    name = "Function f32"
    stable_id = "w06qla56"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 4 - math.tan(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.45, c=0.0, expected=3.516944934383422),
        FormulaTestCase.value(params={}, x=0.45, c=0.375, expected=3.924859057871715),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ganchovski2022FunctionF32Presentation(FormulaPresentation, formula=Ganchovski2022FunctionF32):
    """This class declares what a reader sees of `Ganchovski2022FunctionF32`."""

    param_presentations = ()
    location_in_publication = "f32"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"4 - \tan{\left(\tmp{u} \right)}"
    interval = "[0, 1.5]"
    summary = (
        "A decreasing function with 1 root, steep there because of the tangent's pole, which lies above the upper "
        "bound and 0.245 above that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
