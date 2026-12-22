"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f25`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GanchovskiEtAl2026FunctionF25(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``(x - 4)^5*log(x)``; the formula's interval is ``[3.6, 5.6]``.
    """

    number = (1, 1, 13, 2)
    name = "Function f25"
    stable_id = "mh562f7t"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x - 4) ** 5 * math.log(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (3.6, 5.6)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=4.2, c=0.0, expected=0.0004592270480925853),
        FormulaTestCase.value(params={}, x=4.2, c=0.5, expected=-0.0031792487517499253),
        FormulaTestCase.interval_bounds(params={}, expected=(3.6, 5.6)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF25Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF25):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF25`."""

    param_presentations = ()
    location_in_publication = "Table 2, f25"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u} - 4\right)^{5} \ln{\left(\tmp{u} \right)}"
    interval = "[3.6, 5.6]"
    summary = "A 5th power times a slowly varying logarithm, with a root of multiplicity 5."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
