"""This module holds a formula of Borchers (2026).

The formula comes from the row with the key ``f5`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Borchers2026FunctionF5(Formula):
    """This formula comes from Borchers (2026).

    The survey writes the source's function as ``x^2 - (1 - x)^9``; the formula's interval is ``[-1.4, 1]``.

    Printed root: `0.2592044937`
    """

    number = (1, 3, 5, 5)
    name = "Function f5"
    stable_id = "p9idzkro"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**2 - (1 - x) ** 9

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.4, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.68, c=0.0, expected=-106.14406324783602),
        FormulaTestCase.value(params={}, x=-0.68, c=0.6, expected=-1663.3592428321983),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.4, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Borchers2026FunctionF5Presentation(FormulaPresentation, formula=Borchers2026FunctionF5):
    """This class declares what a reader sees of `Borchers2026FunctionF5`."""

    param_presentations = ()
    location_in_publication = "§5.6, f5"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{2} - \left(1 - \tmp{u}\right)^{9}"
    interval = "[-1.4, 1]"
    summary = (
        "A polynomial of degree 9 with 1 root, below 1 in magnitude on a stretch 1 wide that holds the root, and "
        "steep below that stretch."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
