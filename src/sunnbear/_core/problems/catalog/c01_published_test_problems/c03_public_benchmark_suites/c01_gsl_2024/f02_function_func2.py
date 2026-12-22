"""This module holds a formula of GSL (2024).

The formula comes from the row with the key ``func2`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import sign


class Gsl2024FunctionFunc2(Formula):
    """This formula comes from GSL (2024).

    The survey writes the source's function as ``sqrt(abs(x))*sign(x)``; the formula's interval is ``[-1/3, 1]``.

    Starting point 0.001, where the case's description says `{1.001}`; the derivative given is `1/sqrt(abs(x))`, twice
    the exact derivative
    """

    number = (1, 3, 1, 2)
    name = "Function func2"
    stable_id = "if88zp0j"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.sqrt(abs(x)) * sign(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-0.3333333333333333, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.0666667, c=0.0, expected=0.2581989542968755),
        FormulaTestCase.value(params={}, x=0.0666667, c=0.3325, expected=-0.5155902442831904),
        FormulaTestCase.interval_bounds(params={}, expected=(-0.3333333333333333, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Gsl2024FunctionFunc2Presentation(FormulaPresentation, formula=Gsl2024FunctionFunc2):
    """This class declares what a reader sees of `Gsl2024FunctionFunc2`."""

    param_presentations = ()
    location_in_publication = "test_funcs.c, func2"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\sqrt{\left|{\tmp{u}}\right|} \operatorname{sgn}{\left(\tmp{u} \right)}"
    interval = r"\left[- \frac{1}{3}, 1\right]"
    summary = "The signed square root, with an infinite slope at its root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
