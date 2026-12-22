"""This module holds a formula of Chapra, Canale (2015).

The formula comes from the row with the key ``Fig. 7.8`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ChapraCanale2015Figure78(Formula):
    """This formula comes from Chapra, Canale (2015).

    The survey writes the source's function as ``x^3 - 10*x + 2``; the formula's interval is `[-4, 4]` (Fig. 7.8).

    Roots -3.257897, 0.20081 and 3.057087, by Mathcad's `polyroots`; plotted on `[-4, 4]`.
    """

    number = (1, 4, 6, 5)
    name = "Figure 7.8"
    stable_id = "jhwcd6lr"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**3 - 10 * x + 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-4.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-1.6, c=0.0, expected=13.904),
        FormulaTestCase.value(params={}, x=-1.6, c=0.2, expected=-8.656000000000002),
        FormulaTestCase.interval_bounds(params={}, expected=(-4.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChapraCanale2015Figure78Presentation(FormulaPresentation, formula=ChapraCanale2015Figure78):
    """This class declares what a reader sees of `ChapraCanale2015Figure78`."""

    param_presentations = ()
    location_in_publication = "Fig. 7.8"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{3} - 10 \tmp{u} + 2"
    interval = "[-4, 4]"
    summary = "A cubic with all 3 of its simple roots on the interval."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
