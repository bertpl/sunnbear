"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.6-7`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise267(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``600*x^4 - 550*x^3 + 200*x^2 - 20*x - 1``; the formula's interval is
    ``[0.1, 1]``.

    A solution in the interval to `1E-4` by bisection, Newton, secant, false position and Müller's method.
    """

    number = (1, 4, 7, 50)
    name = "Exercise 2.6-7"
    stable_id = "bhrsqm84"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 600 * x**4 - 550 * x**3 + 200 * x**2 - 20 * x - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.1, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.37, c=0.0, expected=2.3658159999999997),
        FormulaTestCase.value(params={}, x=0.37, c=0.225, expected=-1.106513375),
        FormulaTestCase.interval_bounds(params={}, expected=(0.1, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise267Presentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise267):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise267`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.6-7"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"600 \tmp{u}^{4} - 550 \tmp{u}^{3} + 200 \tmp{u}^{2} - 20 \tmp{u} - 1"
    interval = "[0.1, 1]"
    summary = (
        "A convex quartic with 2 real roots 0.27 apart, of which only the upper one, with a slope of 14, lies on "
        "the interval."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
