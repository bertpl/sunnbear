"""This module holds a formula of Ellithy (2026).

The formula comes from the row with the key ``32`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ellithy2026Problem32(Formula):
    """This formula comes from Ellithy (2026).

    The survey writes the source's function as ``x^4 + 2*x^2 - x - 1``; the formula's interval is ``[-0.5, 0]``.
    """

    number = (1, 2, 18, 15)
    name = "Problem 32"
    stable_id = "ebclt3ga"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**4 + 2 * x**2 - x - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.5, 0.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.35, c=0.0, expected=-0.3899937500000001),
        FormulaTestCase.value(params={}, x=-0.35, c=0.125, expected=-0.022843359375000073),
        FormulaTestCase.interval_bounds(params={}, expected=(-0.5, 0.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem32Presentation(FormulaPresentation, formula=Ellithy2026Problem32):
    """This class declares what a reader sees of `Ellithy2026Problem32`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problem 32"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{4} + 2 \tmp{u}^{2} - \tmp{u} - 1"
    interval = "[-0.5, 0]"
    summary = "A quartic that decreases over the interval, with 1 root that lies 0.72 below the quartic's minimum."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
