"""This module holds a formula of Ganchovski (2022)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ganchovski2022FunctionF42(Formula):
    """This formula comes from Ganchovski (2022).

    The source's function is ``(x^2 - x - 6)*(x^2 - 3*x + 2)``; the formula's interval is ``[0, 4]``.
    """

    number = (1, 3, 4, 16)
    name = "Function f42"
    stable_id = "js8w8iel"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return (x**2 - x - 6) * (x**2 - 3 * x + 2)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.2, c=0.0, expected=0.9216),
        FormulaTestCase.value(params={}, x=1.2, c=0.05, expected=-2.4219),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ganchovski2022FunctionF42Presentation(FormulaPresentation, formula=Ganchovski2022FunctionF42):
    """This class declares what a reader sees of `Ganchovski2022FunctionF42`."""

    param_presentations = ()
    location_in_publication = "f42"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\left(\tmp{u}^{2} - \tmp{u} - 6\right) \left(\tmp{u}^{2} - 3 \tmp{u} + 2\right)"
    interval = "[0, 4]"
    summary = "A quartic with 4 simple roots: 3 on the interval, at a spacing of 1, and 1 below the interval."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
