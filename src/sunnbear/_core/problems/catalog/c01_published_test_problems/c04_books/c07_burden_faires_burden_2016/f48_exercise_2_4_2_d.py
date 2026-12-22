"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.4-2(d)`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise242D(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``exp(3*x) - 27*x^6 + 27*x^4*exp(x) - 9*x^2*exp(2*x)``; the formula's
    interval is ``[3, 5]``.

    As 2.4-2(a). It equals `(exp(x) - 3*x^2)^3`, the cube of 2.3-6(e)'s function.
    """

    number = (1, 4, 7, 48)
    name = "Exercise 2.4-2(d)"
    stable_id = "tej7b54v"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(3 * x) - 27 * x**6 + 27 * x**4 * math.exp(x) - 9 * x**2 * math.exp(2 * x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (3.0, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=4.4, c=0.0, expected=12765.110088002586),
        FormulaTestCase.value(params={}, x=3.6, c=0.5, expected=-291.7044964422511),
        FormulaTestCase.interval_bounds(params={}, expected=(3.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise242DPresentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise242D):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise242D`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.4-2(d)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"e^{3 \tmp{u}} - 27 \tmp{u}^{6} + 27 \tmp{u}^{4} e^{\tmp{u}} - 9 \tmp{u}^{2} e^{2 \tmp{u}}"
    interval = "[3, 5]"
    summary = (
        r"The cube of $e^{\tmp{u}} - 3 \tmp{u}^2$ written out as 4 terms, whose rounding errors decide the cube's "
        r"sign within $3 \cdot 10^{-5}$ of the triple root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
