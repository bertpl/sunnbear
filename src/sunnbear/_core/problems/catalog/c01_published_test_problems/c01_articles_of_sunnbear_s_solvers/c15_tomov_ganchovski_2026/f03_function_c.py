"""This module holds a formula of Tomov, Ganchovski (2026).

The formula comes from the row with the key ``7.6-c`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class TomovGanchovski2026FunctionC(Formula):
    """This formula comes from Tomov, Ganchovski (2026).

    The survey writes the source's function as ``x``; the formula's interval is ``[-1, 1]``.

    The source's check replaces the function's value at the midpoint by NaN, and the solver must then report invalid
    input; the function itself is `x` at every point.
    """

    number = (1, 1, 15, 3)
    name = "Function c"
    stable_id = "bfuuus9g"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        return x - 1.0 * c

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=-0.4),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=-0.9),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class TomovGanchovski2026FunctionCPresentation(FormulaPresentation, formula=TomovGanchovski2026FunctionC):
    """This class declares what a reader sees of `TomovGanchovski2026FunctionC`."""

    param_presentations = ()
    location_in_publication = "Section 7.6, function c"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}"
    interval = "[-1, 1]"
    summary = r"The identity function, shifted so that its root lies at $\x = \c$."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
