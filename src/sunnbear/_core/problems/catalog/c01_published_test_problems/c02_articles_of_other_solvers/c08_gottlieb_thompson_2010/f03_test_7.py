"""This module holds a formula of Gottlieb, Thompson (2010).

The formula comes from the row with the key ``7`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GottliebThompson2010Test7(Formula):
    """This formula comes from Gottlieb, Thompson (2010).

    The survey writes the source's function as ``1/x - 1``; the formula's interval is ``[0.5, 2.0]``.

    Table 2's root `1.0000000000`.
    """

    number = (1, 2, 8, 3)
    name = "Test 7"
    stable_id = "m8pvrueo"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1 / x - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.5, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.95, c=0.0, expected=0.052631578947368474),
        FormulaTestCase.value(params={}, x=0.95, c=0.375, expected=0.7391304347826089),
        FormulaTestCase.interval_bounds(params={}, expected=(0.5, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GottliebThompson2010Test7Presentation(FormulaPresentation, formula=GottliebThompson2010Test7):
    """This class declares what a reader sees of `GottliebThompson2010Test7`."""

    param_presentations = ()
    location_in_publication = "Table 1, test 7"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{1}{\tmp{u}} - 1"
    interval = "[0.5, 2]"
    summary = (
        "A hyperbola, steepest at the lower bound, with a pole below that bound and the hyperbola's root 1 above "
        "the pole."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
