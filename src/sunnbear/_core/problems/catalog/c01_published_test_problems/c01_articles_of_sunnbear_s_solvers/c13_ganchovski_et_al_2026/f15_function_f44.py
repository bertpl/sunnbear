"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f44`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GanchovskiEtAl2026FunctionF44(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``x^5``; the formula's interval is ``[-1, 1.5]``.
    """

    number = (1, 1, 13, 15)
    name = "Function f44"
    stable_id = "h2zz2ptl"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**5

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.25, c=0.0, expected=-0.0009765625),
        FormulaTestCase.value(params={}, x=-0.25, c=0.625, expected=-0.512908935546875),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF44Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF44):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF44`."""

    param_presentations = ()
    location_in_publication = "Table 2, f44"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{5}"
    interval = "[-1, 1.5]"
    summary = "A 5th power, below $10^{-4}$ in magnitude within 0.15 of its root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
