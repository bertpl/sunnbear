"""This module holds a formula of Ellithy (2026).

The formula comes from the row with the key ``21`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ellithy2026Problem21(Formula):
    """This formula comes from Ellithy (2026).

    The survey writes the source's function as ``(x^2 - 4)*(x + 1.5)*(x - 0.5)``; the formula's interval is ``[0, 2]``.
    """

    number = (1, 2, 18, 6)
    name = "Problem 21"
    stable_id = "y1h5oxz7"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x**2 - 4) * (x + 1.5) * (x - 0.5)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.6, c=0.0, expected=-0.7643999999999999),
        FormulaTestCase.value(params={}, x=0.6, c=0.5, expected=2.5536000000000003),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem21Presentation(FormulaPresentation, formula=Ellithy2026Problem21):
    """This class declares what a reader sees of `Ellithy2026Problem21`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problem 21"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u}^{2} - 4\right) \left(\tmp{u} + 1.5\right) \left(\tmp{u} - 0.5\right)"
    interval = "[0, 2]"
    summary = "A quartic that dips below 0 between a simple root and a second simple root 1.5 above it."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
