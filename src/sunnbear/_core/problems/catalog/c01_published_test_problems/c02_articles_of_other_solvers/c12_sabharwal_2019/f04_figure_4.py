"""This module holds a formula of Sabharwal (2019).

The formula comes from the row with the key ``Fig. 4`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Sabharwal2019Figure4(Formula):
    """This formula comes from Sabharwal (2019).

    The survey writes the source's function as ``(1.5 - x)^9 - 8``; the formula's interval is ``[0.00, 1.50]``.

    In Figure 4's run of the false position method, the left endpoint stays fixed. The root is `1.5 - 2^(1/3)`.
    """

    number = (1, 2, 12, 4)
    name = "Figure 4"
    stable_id = "x8tabhwi"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (1.5 - x) ** 9 - 8

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.45, c=0.0, expected=-6.448671784021484),
        FormulaTestCase.value(params={}, x=0.45, c=0.375, expected=16.228904553924778),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Sabharwal2019Figure4Presentation(FormulaPresentation, formula=Sabharwal2019Figure4):
    """This class declares what a reader sees of `Sabharwal2019Figure4`."""

    param_presentations = ()
    location_in_publication = "Fig. 4"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(1.5 - \tmp{u}\right)^{9} - 8"
    interval = "[0, 1.5]"
    summary = (
        r"A function falling steeply through its 1 simple root, then nearly constant at $-8$ around"
        r" $\x = 1.5 + \c$, which lies 1.26 to the right of that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
