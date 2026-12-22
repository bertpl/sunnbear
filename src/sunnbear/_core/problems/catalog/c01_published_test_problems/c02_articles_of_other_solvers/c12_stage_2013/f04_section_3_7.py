"""This module holds a formula of Stage (2013).

The formula comes from the row with the key ``3.7`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Stage2013Section37(Formula):
    """This formula comes from Stage (2013).

    The survey writes the source's function as ``abs(x - 2/3)^0.5 - 0.1`` if ``x <= 2/3``; ``-abs(x - 2/3)^0.5 - 0.1``
    otherwise; the formula's interval is ``[-10, 10]``.
    """

    number = (1, 2, 12, 4)
    name = "Section 3.7"
    stable_id = "ogtc4i04"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        if x <= 2 / 3:
            return abs(x - 2 / 3) ** 0.5 - 0.1
        else:
            return -(abs(x - 2 / 3) ** 0.5) - 0.1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-10.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-4.0, c=0.0, expected=2.060246899469287),
        FormulaTestCase.value(params={}, x=-4.0, c=0.5, expected=3.009126351029605),
        FormulaTestCase.value(params={}, x=5.0, c=0.0, expected=-2.1816659994661327),
        FormulaTestCase.interval_bounds(params={}, expected=(-10.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Stage2013Section37Presentation(FormulaPresentation, formula=Stage2013Section37):
    """This class declares what a reader sees of `Stage2013Section37`."""

    param_presentations = ()
    location_in_publication = "§3.7"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = (
        r"\begin{cases} "
        r"|\tmp{u} - 2/3|^{0.5} - 0.1 & \text{if } \tmp{u} \le 2/3 \\ "
        r"-|\tmp{u} - 2/3|^{0.5} - 0.1 & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-10, 10]"
    summary = (
        r"The signed square root of $2/3 - \tmp{u}$, lowered by 0.1, with its root 0.01 below a point of infinite "
        r"slope."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
