"""This module holds a formula of Suhadolnik (2012).

The formula comes from the row with the key ``18`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Suhadolnik2012Function18(Formula):
    """This formula comes from Suhadolnik (2012).

    The survey writes the source's function as ``x^5``; the formula's interval is ``[-0.5, 1/3]``.

    Section 4 names examples 17 and 18 as cases where `f'(x*) = 0`, on which the methods may converge slowly.
    """

    number = (1, 2, 11, 14)
    name = "Function 18"
    stable_id = "epwo4i2o"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**5

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.5, 0.3333333333333333)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.25, c=0.0, expected=-0.0009765625),
        FormulaTestCase.value(params={}, x=-0.25, c=0.20825, expected=-0.02020748979611757),
        FormulaTestCase.interval_bounds(params={}, expected=(-0.5, 0.3333333333333333)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Suhadolnik2012Function18Presentation(FormulaPresentation, formula=Suhadolnik2012Function18):
    """This class declares what a reader sees of `Suhadolnik2012Function18`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 18"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{5}"
    interval = r"\left[-0.5, \frac{1}{3}\right]"
    summary = "A 5th power, below $10^{-4}$ in magnitude within 0.15 of its root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
