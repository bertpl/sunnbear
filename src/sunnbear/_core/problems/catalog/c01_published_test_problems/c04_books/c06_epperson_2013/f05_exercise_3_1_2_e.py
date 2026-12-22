"""This module holds a formula of Epperson (2013).

The formula comes from the row with the key ``3.1-2(e)`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Epperson2013Exercise312E(Formula):
    """This formula comes from Epperson (2013).

    The survey writes the source's function as ``3 - 2^x``; the formula's interval is ``[0, 2]``.

    3.1-2 asks for the root to an accuracy of 0.1 by bisection, by hand.
    """

    number = (1, 4, 6, 5)
    name = "Exercise 3.1-2(e)"
    stable_id = "ly782c09"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 3 - 2**x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.6, c=0.0, expected=1.484283433489602),
        FormulaTestCase.value(params={}, x=0.6, c=0.5, expected=1.9282265374637069),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise312EPresentation(FormulaPresentation, formula=Epperson2013Exercise312E):
    """This class declares what a reader sees of `Epperson2013Exercise312E`."""

    param_presentations = ()
    location_in_publication = "Exercise 3.1-2(e)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"3 - 2^{\tmp{u}}"
    interval = "[0, 2]"
    summary = (
        "A decreasing exponential with 1 simple root on the interval, across which the slope grows 4-fold in magnitude."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
