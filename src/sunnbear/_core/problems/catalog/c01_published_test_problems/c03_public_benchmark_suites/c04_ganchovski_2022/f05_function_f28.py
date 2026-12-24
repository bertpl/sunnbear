"""This module holds a formula of Ganchovski (2022)."""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ganchovski2022FunctionF28(Formula):
    """This formula comes from Ganchovski (2022).

    The source's function is ``sin((x - 7.14)^3)``; the formula's interval is ``[7, 8]``.

    The source prints ``7.14``, although the function values shown in its plot at ``x = 7`` and ``x = 8`` follow from
    ``7.143``. The formula uses the printed ``7.14``, because roots-fortran (2025) copied that value, so ``7.14`` is the
    constant of a published test problem in both sources.
    """

    number = (1, 3, 4, 5)
    name = "Function f28"
    stable_id = "u4xtswbg"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.sin((x - 7.14) ** 3)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (7.0, 8.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=7.3, c=0.0, expected=0.004095988546763471),
        FormulaTestCase.value(params={}, x=7.3, c=0.25, expected=-0.0007289999354299245),
        FormulaTestCase.interval_bounds(params={}, expected=(7.0, 8.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ganchovski2022FunctionF28Presentation(FormulaPresentation, formula=Ganchovski2022FunctionF28):
    """This class declares what a reader sees of `Ganchovski2022FunctionF28`."""

    param_presentations = ()
    location_in_publication = "f28"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\sin{\left(\left(\tmp{u} - 7.14\right)^{3} \right)}"
    interval = "[7, 8]"
    summary = r"A function with a triple root and values below $3 \cdot 10^{-3}$ in magnitude within 0.14 of that root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
