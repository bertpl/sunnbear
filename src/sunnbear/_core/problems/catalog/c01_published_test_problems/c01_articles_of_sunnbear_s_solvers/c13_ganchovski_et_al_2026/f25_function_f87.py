"""This module holds a formula of Ganchovski et al. (2026).

The formula comes from the row with the key ``f87`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class GanchovskiEtAl2026FunctionF87(Formula):
    """This formula comes from Ganchovski et al. (2026).

    The survey writes the source's function as ``1/(x - 0.5) - 2 - 0.05``; the formula's interval is ``[0.6, 2.0]``.
    """

    number = (1, 1, 13, 25)
    name = "Function f87"
    stable_id = "wpyz38y5"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return 1 / (x - 0.5) - 2 - 0.05

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.6, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.02, c=0.0, expected=-0.126923076923077),
        FormulaTestCase.value(params={}, x=1.02, c=0.35, expected=3.8323529411764694),
        FormulaTestCase.interval_bounds(params={}, expected=(0.6, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GanchovskiEtAl2026FunctionF87Presentation(FormulaPresentation, formula=GanchovskiEtAl2026FunctionF87):
    """This class declares what a reader sees of `GanchovskiEtAl2026FunctionF87`."""

    param_presentations = ()
    location_in_publication = "Table 2, f87"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\frac{1}{\tmp{u} - 0.5} - 2 - 0.05"
    interval = "[0.6, 2]"
    summary = "A hyperbola with a pole below the lower bound, steepest at that bound, and 1 root 0.49 above the pole."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
