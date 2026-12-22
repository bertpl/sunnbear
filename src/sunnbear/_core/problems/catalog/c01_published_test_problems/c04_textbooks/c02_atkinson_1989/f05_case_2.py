"""This module holds a formula of Atkinson (1989).

The formula comes from the row with the key ``§2.8 case (2); P34(ii); P14`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Atkinson1989Case2(Formula):
    """This formula comes from Atkinson (1989).

    The survey writes the source's function as ``x^2 - 1``; the formula's interval is ``[0, 3]``.

    Root 1 (Table 2.14). P14 runs Newton from `x0 = 100,000`.
    """

    number = (1, 4, 2, 5)
    name = "Case (2)"
    stable_id = "ri9vmm19"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**2 - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.9, c=0.0, expected=-0.18999999999999995),
        FormulaTestCase.value(params={}, x=0.9, c=0.75, expected=-0.9775),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Atkinson1989Case2Presentation(FormulaPresentation, formula=Atkinson1989Case2):
    """This class declares what a reader sees of `Atkinson1989Case2`."""

    param_presentations = ()
    location_in_publication = "§2.8 case (2); Problem 34(ii); Problem 14"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{2} - 1"
    interval = "[0, 3]"
    summary = r"A parabola with its vertex at $\x = \c$ and 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
