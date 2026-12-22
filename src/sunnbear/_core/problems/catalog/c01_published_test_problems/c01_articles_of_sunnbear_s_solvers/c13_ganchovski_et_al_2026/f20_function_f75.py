"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f75`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY
from sunnbear._core.utils.math_functions import sign


class GanchovskiEtAl2026FunctionF75(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``sign(3*x - 1)*(1 - sqrt(1 - (3*x - 1)^2/81))``; the formula's interval
    is ``[-1, 1]``.
    """

    number = (1, 1, 13, 20)
    name = "Function f75"
    stable_id = "ete4f1p9"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return sign(3 * x - 1) * (1 - math.sqrt(1 - (3 * x - 1) ** 2 / 81))

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=-0.030336700921269832),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=-0.08841475751250358),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF75Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF75):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF75`."""

    param_presentations = ()
    location_in_publication = "Table 2, f75"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\operatorname{sgn}{\left(3 \tmp{u} - 1 \right)} \left(1 - \sqrt{1 - \frac{\left(3 \tmp{u}"
        r" - 1\right)^{2}}{81}}\right)"
    )
    interval = "[-1, 1]"
    summary = (
        r"A pair of elliptical arcs that cross 0 at the root with a slope of 0, exactly 0 in floating point on a "
        r'band $4.5 \cdot 10^{-8}$ wide, referred to in the source as "Circles".'
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
