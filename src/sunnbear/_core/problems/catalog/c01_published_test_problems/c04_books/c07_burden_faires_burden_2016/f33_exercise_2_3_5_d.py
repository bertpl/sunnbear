"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.3-5(d)`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise235D(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``x - 0.8 - 0.2*sin(x)``; the formula's interval is ``[0, pi/2]``.

    Newton to `1E-4`.
    """

    number = (1, 4, 7, 33)
    name = "Exercise 2.3-5(d)"
    stable_id = "kniu1wsu"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x - 0.8 - 0.2 * math.sin(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.5707963267948966)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.471239, c=0.0, expected=-0.4195591181175867),
        FormulaTestCase.value(params={}, x=0.471239, c=0.3925, expected=-0.7369925327627277),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.5707963267948966)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise235DPresentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise235D):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise235D`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.3-5(d)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u} - 0.8 - 0.2 \sin{\left(\tmp{u} \right)}"
    interval = r"\left[0, \frac{\pi}{2}\right]"
    summary = "Kepler's equation for an orbit of eccentricity 0.2, nearly linear on the interval, with 1 simple root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
