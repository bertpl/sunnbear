"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f85`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GanchovskiEtAl2026FunctionF85(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``sin(x) - 0.5*x - 0.3``; the formula's interval is ``[-10.0, 10.0]``.
    """

    number = (1, 1, 13, 23)
    name = "Function f85"
    stable_id = "pl337owm"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.sin(x) - 0.5 * x - 0.3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-10.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-4.0, c=0.0, expected=2.456802495307928),
        FormulaTestCase.value(params={}, x=-4.0, c=0.5, expected=3.7878815147582436),
        FormulaTestCase.interval_bounds(params={}, expected=(-10.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF85Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF85):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF85`."""

    param_presentations = ()
    location_in_publication = "Table 2, f85"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\sin{\left(\tmp{u} \right)} - 0.5 \tmp{u} - 0.3"
    interval = "[-10, 10]"
    summary = "A sine minus a line, with 3 roots, the upper 2 on either side of a local maximum only 0.042 above 0."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
