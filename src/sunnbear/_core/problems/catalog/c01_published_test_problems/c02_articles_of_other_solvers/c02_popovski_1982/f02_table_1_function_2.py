"""This module holds a formula of Popovski (1982)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Popovski1982Table1Function2(Formula):
    """This formula comes from Popovski (1982).

    The source's function is ``((x - 3)*x - 9)*x - 6``; the formula's interval is ``[0, 8]``.
    """

    number = (1, 2, 2, 2)
    name = "Table 1, function 2"
    stable_id = "qad33ckg"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return ((x - 3.0) * x - 9.0) * x - 6.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 8.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=2.4, c=0.0, expected=-31.056),
        FormulaTestCase.value(params={}, x=2.4, c=0.2, expected=-10.015999999999998),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Popovski1982Table1Function2Presentation(FormulaPresentation, formula=Popovski1982Table1Function2):
    """This class declares what a reader sees of `Popovski1982Table1Function2`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 2"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\left(\left(\tmp{u} - 3\right) \tmp{u} - 9\right) \tmp{u} - 6"
    interval = "[0, 8]"
    summary = (
        "A cubic that falls from a local maximum of $-1$ to a local minimum and then rises steeply, with 1 simple "
        "root on the rise."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
