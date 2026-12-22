"""This module holds a formula of Sabharwal (2019).

The formula comes from the row with the key ``T2.5`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Sabharwal2019Function5(Formula):
    """This formula comes from Sabharwal (2019).

    The survey writes the source's function as ``x^2 + 2*x - 7``; the formula's interval is ``[1, 3]``.
    """

    number = (1, 2, 12, 7)
    name = "Function 5"
    stable_id = "q3o00ne7"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**2 + 2 * x - 7

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.6, c=0.0, expected=-1.2399999999999995),
        FormulaTestCase.value(params={}, x=1.6, c=0.5, expected=-3.5899999999999994),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Sabharwal2019Function5Presentation(FormulaPresentation, formula=Sabharwal2019Function5):
    """This class declares what a reader sees of `Sabharwal2019Function5`."""

    param_presentations = ()
    location_in_publication = "Table 2, function 5"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{2} + 2 \tmp{u} - 7"
    interval = "[1, 3]"
    summary = r"A quadratic whose only root on the interval lies at $\x = 2\sqrt{2} - 1 + \c$."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
