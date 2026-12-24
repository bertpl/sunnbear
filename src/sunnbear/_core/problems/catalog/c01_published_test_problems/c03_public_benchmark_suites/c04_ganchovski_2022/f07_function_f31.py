"""This module holds a formula of Ganchovski (2022)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ganchovski2022FunctionF31(Formula):
    """This formula comes from Ganchovski (2022).

    The source's function is ``pi - 1/x``; the formula's interval is ``[0.05, 5]``.
    """

    number = (1, 3, 4, 7)
    name = "Function f31"
    stable_id = "f1flx2nm"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.pi - 1.0 / x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.05, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.535, c=0.0, expected=2.4901268555441907),
        FormulaTestCase.value(params={}, x=1.535, c=0.12375, expected=-0.2197518842253342),
        FormulaTestCase.interval_bounds(params={}, expected=(0.05, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ganchovski2022FunctionF31Presentation(FormulaPresentation, formula=Ganchovski2022FunctionF31):
    """This class declares what a reader sees of `Ganchovski2022FunctionF31`."""

    param_presentations = ()
    location_in_publication = "f31"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\pi - \frac{1}{\tmp{u}}"
    interval = "[0.05, 5]"
    summary = (
        "An increasing function with a pole just below the lower bound, steep next to that bound and nearly flat "
        "over most of the interval."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
