"""This module holds a formula of Stage (2013).

The formula comes from the row with the key ``3.9`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Stage2013Section39(Formula):
    """This formula comes from Stage (2013).

    The survey writes the source's function as ``abs(x - 2/3)^0.2`` if ``x <= 2/3``; ``-abs(x - 2/3)^0.2`` otherwise;
    the formula's interval is ``[-10, 10]``.
    """

    number = (1, 1, 10, 6)
    name = "Section 3.9"
    stable_id = "p52prj8w"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        if x <= 2 / 3:
            return abs(x - 2 / 3) ** 0.2
        else:
            return -(abs(x - 2 / 3) ** 0.2)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-10.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-4.0, c=0.0, expected=1.3608221078587388),
        FormulaTestCase.value(params={}, x=-4.0, c=0.5, expected=1.574183473407022),
        FormulaTestCase.value(params={}, x=5.0, c=0.0, expected=-1.3408012912084573),
        FormulaTestCase.interval_bounds(params={}, expected=(-10.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Stage2013Section39Presentation(FormulaPresentation, formula=Stage2013Section39):
    """This class declares what a reader sees of `Stage2013Section39`."""

    param_presentations = ()
    location_in_publication = "§3.9"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = (
        r"\begin{cases} "
        r"|\tmp{u} - 2/3|^{0.2} & \text{if } \tmp{u} \le 2/3 \\ "
        r"-|\tmp{u} - 2/3|^{0.2} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-10, 10]"
    summary = (
        r"The signed 5th root of $2/3 - \tmp{u}$, with an infinite slope at its root and a magnitude of 0.1 only "
        r"$10^{-5}$ from that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
