"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f34`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GanchovskiEtAl2026FunctionF34(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``cos(x) - x``; the formula's interval is ``[-11, 9]``.
    """

    number = (1, 1, 13, 6)
    name = "Function f34"
    stable_id = "i31z8mot"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return math.cos(x) - x

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-11.0, 9.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-5.0, c=0.0, expected=5.283662185463227),
        FormulaTestCase.value(params={}, x=-5.0, c=0.5, expected=9.160928470923547),
        FormulaTestCase.interval_bounds(params={}, expected=(-11.0, 9.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF34Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF34):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF34`."""

    param_presentations = ()
    location_in_publication = "Table 2, f34"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\cos{\left(\tmp{u} \right)} - \tmp{u}"
    interval = "[-11, 9]"
    summary = (
        r"A decreasing function with 1 root, at $10 \c$ plus the fixed point of the cosine, and a slope of 0 at "
        r"every second inflection, $2 \pi$ apart."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
