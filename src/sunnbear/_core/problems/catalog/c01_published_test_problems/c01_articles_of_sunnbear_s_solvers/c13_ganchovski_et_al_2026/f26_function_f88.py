"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f88`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GanchovskiEtAl2026FunctionF88(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``log(x) - x + 2 - 0.05``; the formula's interval is ``[0.1, 3.0]``.
    """

    number = (1, 1, 13, 26)
    name = "Function f88"
    stable_id = "zn6c1mbx"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.log(x) - x + 2 - 0.05

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.1, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.97, c=0.0, expected=0.9495407925152914),
        FormulaTestCase.value(params={}, x=0.97, c=0.725, expected=0.29850293156258995),
        FormulaTestCase.interval_bounds(params={}, expected=(0.1, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF88Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF88):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF88`."""

    param_presentations = ()
    location_in_publication = "Table 2, f88"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\ln{\left(\tmp{u} \right)} - \tmp{u} + 2 - 0.05"
    interval = "[0.1, 3]"
    summary = "A logarithm minus a line, with 1 root near the lower bound and a second root just above the upper bound."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
