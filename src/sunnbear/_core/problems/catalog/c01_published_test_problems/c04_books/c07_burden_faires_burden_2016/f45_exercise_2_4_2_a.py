"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.4-2(a)`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise242A(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``1 - 4*x*cos(x) + 2*x^2 + cos(2*x)``; the formula's interval is ``[0,
    1]``.

    Newton to `1E-5`. It equals `2*(x - cos(x))^2`.
    """

    number = (1, 4, 7, 45)
    name = "Exercise 2.4-2(a)"
    stable_id = "weuak3bl"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1 - 4 * x * math.cos(x) + 2 * x**2 + math.cos(2 * x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.3, c=0.0, expected=0.8589318279589511),
        FormulaTestCase.value(params={}, x=0.3, c=0.25, expected=1.8002541131990326),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise242APresentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise242A):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise242A`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.4-2(a)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"1 - 4 \tmp{u} \cos{\left(\tmp{u} \right)} + 2 \tmp{u}^{2} + \cos{\left(2 \tmp{u} \right)}"
    interval = "[0, 1]"
    summary = (
        r"Twice the square of $\tmp{u} - \cos(\tmp{u})$ written out, with a double root and rounding errors that "
        r"turn the function negative within about $10^{-8}$ of that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
