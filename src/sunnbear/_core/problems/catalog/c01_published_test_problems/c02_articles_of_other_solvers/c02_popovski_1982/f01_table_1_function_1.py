"""This module holds a formula of Popovski (1982)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Popovski1982Table1Function1(Formula):
    """This formula comes from Popovski (1982).

    The source's function is ``(x - 1)*x*x - 1``; the formula's interval is ``[0, 5]``.
    """

    number = (1, 2, 2, 1)
    name = "Table 1, function 1"
    stable_id = "wrc6psfe"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return (x - 1.0) * x * x - 1.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.5, c=0.0, expected=0.125),
        FormulaTestCase.value(params={}, x=1.5, c=0.125, expected=-1.046875),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Popovski1982Table1Function1Presentation(FormulaPresentation, formula=Popovski1982Table1Function1):
    """This class declares what a reader sees of `Popovski1982Table1Function1`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 1"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\left(\tmp{u} - 1\right) \tmp{u} \tmp{u} - 1"
    interval = "[0, 5]"
    summary = (
        "A cubic that stays between $-1.15$ and $-1$ from 1.47 to 0.47 below its 1 simple root, and rises steeply "
        "above that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
