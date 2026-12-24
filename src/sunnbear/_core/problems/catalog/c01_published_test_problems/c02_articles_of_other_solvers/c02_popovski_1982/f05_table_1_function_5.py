"""This module holds a formula of Popovski (1982)."""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Popovski1982Table1Function5(Formula):
    """This formula comes from Popovski (1982).

    The source's function is ``(x - 1)*x^6 - 1``; the formula's interval is ``[0, 3]``.
    """

    number = (1, 2, 2, 5)
    name = "Table 1, function 5"
    stable_id = "ck1k3z87"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x - 1.0) * x**6 - 1.0

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.9, c=0.0, expected=-1.0531441),
        FormulaTestCase.value(params={}, x=0.9, c=0.75, expected=-1.00000968203125),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Popovski1982Table1Function5Presentation(FormulaPresentation, formula=Popovski1982Table1Function5):
    """This class declares what a reader sees of `Popovski1982Table1Function5`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 5"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u} - 1\right) \tmp{u}^{6} - 1"
    interval = "[0, 3]"
    summary = (
        "A polynomial of degree 7 with 1 simple root, steep above that root and within 0.06 of $-1$ from 1.26 to "
        "0.26 below that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
