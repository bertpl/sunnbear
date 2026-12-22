"""This module holds a formula of Galdino (2011).

The formula comes from the row with the key ``f2`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Galdino2011FunctionF2(Formula):
    """This formula comes from Galdino (2011).

    The survey writes the source's function as ``(x - 4)^5*log(x)``; the formula's interval is ``[3.5, 4.5]``.

    The article prints `ln`. The appendix states a zero of multiplicity 5 at `x = 4`.
    """

    number = (1, 2, 9, 2)
    name = "Function f2"
    stable_id = "w9fhsi3g"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x - 4) ** 5 * math.log(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (3.5, 4.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=3.8, c=0.0, expected=-0.0004272003413543507),
        FormulaTestCase.value(params={}, x=3.8, c=0.25, expected=-0.02337874657447599),
        FormulaTestCase.interval_bounds(params={}, expected=(3.5, 4.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Galdino2011FunctionF2Presentation(FormulaPresentation, formula=Galdino2011FunctionF2):
    """This class declares what a reader sees of `Galdino2011FunctionF2`."""

    param_presentations = ()
    location_in_publication = "Table IV, f2"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u} - 4\right)^{5} \ln{\left(\tmp{u} \right)}"
    interval = "[3.5, 4.5]"
    summary = (
        r"A 5th power times a slowly varying logarithm, with a root of multiplicity 5 and values below $1.5 \cdot "
        r"10^{-5}$ in magnitude within 0.1 of that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
