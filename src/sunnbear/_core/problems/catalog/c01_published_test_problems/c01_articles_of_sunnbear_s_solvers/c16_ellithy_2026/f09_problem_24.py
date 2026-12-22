"""This module holds a formula of Ellithy (2026).

The formula comes from the row with the key ``24`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ellithy2026Problem24(Formula):
    """This formula comes from Ellithy (2026).

    The survey writes the source's function as ``1 - 0.61 * x``; the formula's interval is ``[1.5, 2.0]``.
    """

    number = (1, 1, 16, 9)
    name = "Problem 24"
    stable_id = "dqb28knl"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1 - 0.61 * x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.5, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.65, c=0.0, expected=-0.006499999999999946),
        FormulaTestCase.value(params={}, x=1.65, c=0.125, expected=0.06975000000000005),
        FormulaTestCase.interval_bounds(params={}, expected=(1.5, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem24Presentation(FormulaPresentation, formula=Ellithy2026Problem24):
    """This class declares what a reader sees of `Ellithy2026Problem24`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problem 24"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"1 - 0.61 \tmp{u}"
    interval = "[1.5, 2]"
    summary = "A decreasing line with its root on the interval."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
