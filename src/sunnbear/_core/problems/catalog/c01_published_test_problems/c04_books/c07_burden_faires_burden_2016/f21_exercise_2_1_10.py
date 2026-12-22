"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.1-10`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise2110(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``x^2 - 1 = exp(1 - x^2)``; the formula's interval is ``[-2, 0]``.

    Bisection to `1E-3`, after a sketch of both sides.
    """

    number = (1, 4, 7, 21)
    name = "Exercise 2.1-10"
    stable_id = "otifp3zx"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x**2 - 1) - (math.exp(1 - x**2))

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-2.0, 0.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-1.4, c=0.0, expected=0.5771071140248877),
        FormulaTestCase.value(params={}, x=-1.4, c=0.5, expected=2.5364654562369426),
        FormulaTestCase.interval_bounds(params={}, expected=(-2.0, 0.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise2110Presentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise2110):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise2110`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.1-10"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{2} - 1 - e^{1 - \tmp{u}^{2}}"
    interval = "[-2, 0]"
    summary = (
        r"A function symmetric about its minimum at $\x = \c$ and decreasing through 1 simple root on the "
        r"interval."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
