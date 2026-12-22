"""This module holds a formula of Dowell, Jarratt (1972).

The formula comes from the row with the key ``Table 1`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class DowellJarratt1972Table1(Formula):
    """This formula comes from Dowell, Jarratt (1972).

    The survey writes the source's function as ``x^3 + 1``; the formula's interval is ``[-2, 0]``.

    Root `-1`. Starting values `x0 = 0`, `x1 = -2`. The formula keeps the article's form. sunnbear's
    `tests/solvers/bracketing/pegasus/test_paper.py` solves the mirrored `1 - x^3` on `[0, 2]`, because sunnbear's
    `Pegasus` takes the upper bound as its newest starting point.
    """

    number = (1, 1, 2, 1)
    name = "Table 1"
    stable_id = "afs51yr0"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**3 + 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.0, 0.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-1.4, c=0.0, expected=-1.7439999999999996),
        FormulaTestCase.value(params={}, x=-1.4, c=0.5, expected=-5.858999999999999),
        FormulaTestCase.interval_bounds(params={}, expected=(-2.0, 0.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DowellJarratt1972Table1Presentation(FormulaPresentation, formula=DowellJarratt1972Table1):
    """This class declares what a reader sees of `DowellJarratt1972Table1`."""

    param_presentations = ()
    location_in_publication = "Table 1"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{3} + 1"
    interval = "[-2, 0]"
    summary = r"A cubic whose slope falls to 0 at $\x = \c$, a distance of 1 above the cubic's 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
