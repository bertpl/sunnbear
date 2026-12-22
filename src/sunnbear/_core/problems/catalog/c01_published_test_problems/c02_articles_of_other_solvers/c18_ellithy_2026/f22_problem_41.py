"""This module holds a formula of Ellithy (2026).

The formula comes from the row with the key ``41`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ellithy2026Problem41(Formula):
    """This formula comes from Ellithy (2026).

    The survey writes the source's function as ``(x + 0.3)^7 - 0.01``; the formula's interval is ``[-2, 1]``.
    """

    number = (1, 2, 18, 22)
    name = "Problem 41"
    stable_id = "jm68g92m"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x + 0.3) ** 7 - 0.01

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-1.1, c=0.0, expected=-0.21971520000000017),
        FormulaTestCase.value(params={}, x=-1.1, c=0.75, expected=-21.504229774218757),
        FormulaTestCase.interval_bounds(params={}, expected=(-2.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem41Presentation(FormulaPresentation, formula=Ellithy2026Problem41):
    """This class declares what a reader sees of `Ellithy2026Problem41`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problem 41"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u} + 0.3\right)^{7} - 0.01"
    interval = "[-2, 1]"
    summary = (
        r"A 7th power, nearly flat around $\x = \c - 0.3$, with 1 root and values below 0.02 in magnitude on a "
        r"band 1.12 wide that holds that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
