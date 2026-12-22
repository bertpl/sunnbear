"""This module holds a formula of Sabharwal (2019).

The formula comes from the row with the key ``Fig. 1`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Sabharwal2019Figure1(Formula):
    """This formula comes from Sabharwal (2019).

    The survey writes the source's function as ``4 - (x - 1)^3``; the formula's interval is ``[1.00, 4.00]``.

    In Figure 1's run of the false position method, the right endpoint stays fixed. The root is `1 + 4^(1/3)`.
    """

    number = (1, 2, 13, 1)
    name = "Figure 1"
    stable_id = "cftwa890"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 4 - (x - 1) ** 3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.9, c=0.0, expected=3.2710000000000004),
        FormulaTestCase.value(params={}, x=1.9, c=0.75, expected=3.996625),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Sabharwal2019Figure1Presentation(FormulaPresentation, formula=Sabharwal2019Figure1):
    """This class declares what a reader sees of `Sabharwal2019Figure1`."""

    param_presentations = ()
    location_in_publication = "Fig. 1"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"4 - \left(\tmp{u} - 1\right)^{3}"
    interval = "[1, 4]"
    summary = "A decreasing cubic with 1 simple root and a stationary inflection point 1.59 below that root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
