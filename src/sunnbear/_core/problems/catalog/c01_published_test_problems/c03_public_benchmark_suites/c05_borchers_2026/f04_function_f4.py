"""This module holds a formula of Borchers (2026).

The formula comes from the row with the key ``f4`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Borchers2026FunctionF4(Formula):
    """This formula comes from Borchers (2026).

    The survey writes the source's function as ``2*(x*exp(-9) - exp(-9*x)) + 1``; the formula's interval is ``[-0.5,
    0.7]``.

    Printed root: `0.07701424135`
    """

    number = (1, 3, 5, 4)
    name = "Function f4"
    stable_id = "upymd18t"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 2 * (x * math.exp(-9) - math.exp(-9 * x)) + 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.5, 0.7)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.14, c=0.0, expected=-6.050877529475909),
        FormulaTestCase.value(params={}, x=-0.14, c=0.3, expected=-103.9147604988257),
        FormulaTestCase.interval_bounds(params={}, expected=(-0.5, 0.7)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Borchers2026FunctionF4Presentation(FormulaPresentation, formula=Borchers2026FunctionF4):
    """This class declares what a reader sees of `Borchers2026FunctionF4`."""

    param_presentations = ()
    location_in_publication = "§5.6, f4"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"2 \left(\frac{\tmp{u}}{e^{9}} - e^{- 9 \tmp{u}}\right) + 1"
    interval = "[-0.5, 0.7]"
    summary = (
        "An exponential plus a negligible linear term, with 1 root, steep toward the lower bound and nearly flat at"
        " about 1 from 0.5 above that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
