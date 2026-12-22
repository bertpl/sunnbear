"""This module holds a formula of Kumar, Srivastav (2026).

The formula comes from the row with the key ``f5`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class KumarSrivastav2026FunctionF5(Formula):
    """This formula comes from Kumar, Srivastav (2026).

    The survey writes the source's function as ``log(1 + x) - 0.4``; the formula's interval is ``[0, 1]``.

    Stated root `e^0.4 - 1`, so the log is natural.
    """

    number = (1, 2, 16, 4)
    name = "Function f5"
    stable_id = "t29zk6d1"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.log(1 + x) - 0.4

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.3, c=0.0, expected=-0.13763573553250896),
        FormulaTestCase.value(params={}, x=0.3, c=0.25, expected=-0.35120983583056803),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class KumarSrivastav2026FunctionF5Presentation(FormulaPresentation, formula=KumarSrivastav2026FunctionF5):
    """This class declares what a reader sees of `KumarSrivastav2026FunctionF5`."""

    param_presentations = ()
    location_in_publication = "Table 3, f5"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\ln{\left(1 + \tmp{u} \right)} - 0.4"
    interval = "[0, 1]"
    summary = (
        r"An increasing, concave function with 1 simple root, 1.49 above a logarithmic singularity where the "
        r"function tends to $-\infty$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
