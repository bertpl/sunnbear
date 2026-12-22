"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.1-1`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise211(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``sqrt(x) - cos(x)``; the formula's interval is ``[0, 1]``.

    Bisection to `p3`.

    The formula keeps its interval, adds ``c`` to the function's value, and does not shift x.

    c-range calibration rejects a shift along x, because a shift by any ``c > 0`` evaluates ``sqrt(x)`` left of
    ``a = 0``, outside its domain.
    """

    number = (1, 4, 7, 9)
    name = "Exercise 2.1-1"
    stable_id = "imxfhjc5"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x``, and add ``c``."""
        return math.sqrt(x) - math.cos(x) + c

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.3, c=0.0, expected=-0.4076139316204399),
        FormulaTestCase.value(params={}, x=0.3, c=0.25, expected=-0.1576139316204399),
        FormulaTestCase.value(params={}, x=0.0, c=0.25, expected=-0.75),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise211Presentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise211):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise211`."""

    param_presentations = ()
    location_in_publication = "Exercise 2.1-1"
    expression = r"\sqrt{\x} - \cos{\left(\x \right)} + \c"
    interval = "[0, 1]"
    summary = "An increasing function with an infinite slope at the lower bound and 1 simple root."
    notes = (
        (
            r"$\c$ shifts the function along the y-axis, not along x as for most "
            r"published test problems, because a shift along x by any $\c > 0$ evaluates $\sqrt{\x}$ left of 0, "
            "outside its domain."
        ),
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
