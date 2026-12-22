"""This module holds a formula of Ridders (1979).

The formula comes from the row with the key ``III.3`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ridders1979Function3(Formula):
    """This formula comes from Ridders (1979).

    The survey writes the source's function as ``sin(pi*x/180)``; the formula's interval is ``[10, 280]``.

    `x` is in degrees, so the root is `180`. The article prints `sin x`; the formula converts `x` from degrees to
    radians. The article calls it a trivial example. sunnbear's `tests/solvers/bracketing/ridders/test_paper.py` writes
    it as `sin(radians(x))`.
    """

    number = (1, 1, 4, 4)
    name = "Function 3"
    stable_id = "ojfnx49q"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 100.0 * c
        return math.sin(math.pi * x / 180)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (10.0, 280.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=91.0, c=0.0, expected=0.9998476951563913),
        FormulaTestCase.value(params={}, x=91.0, c=0.675, expected=0.3987490689252462),
        FormulaTestCase.interval_bounds(params={}, expected=(10.0, 280.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ridders1979Function3Presentation(FormulaPresentation, formula=Ridders1979Function3):
    """This class declares what a reader sees of `Ridders1979Function3`."""

    param_presentations = ()
    location_in_publication = "Section III, function 3"
    definitions = ((r"\tmp{u}", r"\x - 100 \c"),)
    expression = r"\sin{\left(\frac{\pi \tmp{u}}{180} \right)}"
    interval = "[10, 280]"
    summary = (
        "The sine of an angle given in degrees, with 1 simple root, which lies 90 above a maximum and 90 below a "
        "minimum."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=100.0)
