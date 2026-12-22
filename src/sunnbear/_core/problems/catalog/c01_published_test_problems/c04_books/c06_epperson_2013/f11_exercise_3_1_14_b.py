"""This module holds a formula of Epperson (2013).

The formula comes from the row with the key ``3.1-14(b)`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Epperson2013Exercise3114B(Formula):
    """This formula comes from Epperson (2013).

    The survey writes the source's function as ``1/(x - 1)``; the formula's interval is ``[0, 3]``.

    No root: a pole at `x = 1`. As 3.1-14(a).
    """

    number = (1, 4, 6, 11)
    name = "Exercise 3.1-14(b)"
    stable_id = "wiyk0mzc"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1 / (x - 1)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.9, c=0.0, expected=-10.000000000000002),
        FormulaTestCase.value(params={}, x=0.9, c=0.75, expected=-1.1764705882352942),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise3114BPresentation(FormulaPresentation, formula=Epperson2013Exercise3114B):
    """This class declares what a reader sees of `Epperson2013Exercise3114B`."""

    param_presentations = ()
    location_in_publication = "Exercise 3.1-14(b)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{1}{\tmp{u} - 1}"
    interval = "[0, 3]"
    summary = r"A hyperbola that changes sign only at the pole, jumping from $-\infty$ to $+\infty$, and has no root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
