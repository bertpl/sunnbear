"""This module holds a formula of Chapra, Canale (2015)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class ChapraCanale2015Problem59(Formula):
    """This formula comes from Chapra, Canale (2015).

    The source's equation is ``x^2*abs(cos(sqrt(x))) = 5``; the formula's interval is ``[0, 5]``.

    The problem asks for a plot of the function on the interval, and then for its smallest positive root by false
    position to `es = 1%`.

    The formula keeps its interval, adds ``c`` to the function's value, and does not shift x.

    c-range calibration rejects a shift along x, because a shift by any ``c > 0`` evaluates ``sqrt(x)`` left of
    ``a = 0``, outside its domain.
    """

    number = (1, 4, 8, 18)
    name = "Problem 5.9"
    stable_id = "eonqsn6z"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x``, and add ``c``."""
        return x**2 * abs(math.cos(math.sqrt(x))) - 5 + c

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.5, c=0.0, expected=-4.236831524779369),
        FormulaTestCase.value(params={}, x=1.5, c=0.25, expected=-3.986831524779369),
        FormulaTestCase.value(params={}, x=4.0, c=0.0, expected=1.6583493847542785),
        FormulaTestCase.value(params={}, x=0.0, c=-0.25, expected=-5.25),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class ChapraCanale2015Problem59Presentation(FormulaPresentation, formula=ChapraCanale2015Problem59):
    """This class declares what a reader sees of `ChapraCanale2015Problem59`."""

    param_presentations = ()
    location_in_publication = "Prob. 5.9"
    expression = r"\x^{2} \left|\cos{\left(\sqrt{\x} \right)}\right| - 5 + \c"
    interval = "[0, 5]"
    summary = (
        r"A function that rises to a local maximum, falls to a kink at $\x = \pi^2/4$, and rises steeply above that "
        r"kink, with 1 simple root at $\c = 0$."
    )
    notes = (
        (
            r"$\c$ shifts the function along the y-axis, not along x as for most "
            r"published test problems, because a shift along x by any $\c > 0$ evaluates $\sqrt{\x}$ left of 0, "
            "outside its domain."
        ),
    )
    effect_of_c = ShiftsXOrY(y_shift_per_unit_of_c=1.0)
