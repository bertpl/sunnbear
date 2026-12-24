"""This module holds a formula of Ganchovski (2022)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ganchovski2022FunctionF45(Formula):
    """This formula comes from Ganchovski (2022).

    The source's function is ``x^7``; the formula's interval is ``[-1, 1.5]``.
    """

    number = (1, 3, 4, 19)
    name = "Function f45"
    stable_id = "ncwa2cvu"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**7

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.25, c=0.0, expected=-6.103515625e-05),
        FormulaTestCase.value(params={}, x=-0.25, c=0.625, expected=-0.39269590377807617),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ganchovski2022FunctionF45Presentation(FormulaPresentation, formula=Ganchovski2022FunctionF45):
    """This class declares what a reader sees of `Ganchovski2022FunctionF45`."""

    param_presentations = ()
    location_in_publication = "f45"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{7}"
    interval = "[-1, 1.5]"
    summary = "A 7th power, below $10^{-4}$ in magnitude within 0.26 of its root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
