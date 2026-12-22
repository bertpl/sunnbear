"""This module holds a formula of Epperson (2013).

The formula comes from the row with the key ``3.1-3(h); 3.2-5(e); 3.3-3(g)`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Epperson2013Exercise313H(Formula):
    """This formula comes from Epperson (2013).

    The survey writes the source's function as ``x^2 - sin(x)``; the formula's interval is ``[0, pi]``.

    Bisection to `1E-6`; Newton from `x0 = 1/2`.
    """

    number = (1, 4, 6, 8)
    name = "Exercise 3.1-3(h)"
    stable_id = "jfj4o9tc"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**2 - math.sin(x)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 3.141592653589793)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.942478, c=0.0, expected=0.07924766624610098),
        FormulaTestCase.value(params={}, x=0.942478, c=0.785, expected=-0.1320285948907636),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 3.141592653589793)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise313HPresentation(FormulaPresentation, formula=Epperson2013Exercise313H):
    """This class declares what a reader sees of `Epperson2013Exercise313H`."""

    param_presentations = ()
    location_in_publication = "Exercises 3.1-3(h), 3.2-5(e), 3.3-3(g)"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{2} - \sin{\left(\tmp{u} \right)}"
    interval = r"[0, \pi]"
    summary = r"A convex function with 2 simple roots, 1 of them at $\x = \c$."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
