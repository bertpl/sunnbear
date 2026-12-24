"""This module holds a formula of Le (1984)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Le1984Table31(Formula):
    """This formula comes from Le (1984).

    The source's function is ``sin(x) - x/2``; the formula's interval is ``[pi/2, pi]``.
    """

    number = (1, 5, 1, 1)
    name = "Table 3.1"
    stable_id = "w9ql5ysx"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.sin(x) - x / 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.5707963267948966, 3.141592653589793)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=2.04204, c=0.0, expected=-0.13001564370207735),
        FormulaTestCase.value(params={}, x=2.04204, c=0.3925, expected=0.17213131859316824),
        FormulaTestCase.interval_bounds(params={}, expected=(1.5707963267948966, 3.141592653589793)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Le1984Table31Presentation(FormulaPresentation, formula=Le1984Table31):
    """This class declares what a reader sees of `Le1984Table31`."""

    param_presentations = ()
    location_in_publication = "Section 3.3, Table 3.1"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\sin{\left(\tmp{u} \right)} - \frac{\tmp{u}}{2}"
    interval = r"\left[\frac{\pi}{2}, \pi\right]"
    summary = (
        r"A function with 1 simple root, and a slope that triples in magnitude from $\x = \c + \pi/2$ to $\x ="
        r" \c + \pi$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
