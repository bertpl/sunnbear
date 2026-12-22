"""This module holds a formula of Ellithy (2026).

The formula comes from the row with the key ``36`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ellithy2026Problem36(Formula):
    """This formula comes from Ellithy (2026).

    The survey writes the source's function as ``(x - 1.8)^6 * (x - 1.81)``; the formula's interval is ``[0, 2]``.
    """

    number = (1, 1, 16, 19)
    name = "Problem 36"
    stable_id = "hb9459qy"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (x - 1.8) ** 6 * (x - 1.81)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 2.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.6, c=0.0, expected=-3.6130406400000004),
        FormulaTestCase.value(params={}, x=0.6, c=0.5, expected=-41.27524299),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 2.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem36Presentation(FormulaPresentation, formula=Ellithy2026Problem36):
    """This class declares what a reader sees of `Ellithy2026Problem36`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problem 36"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(\tmp{u} - 1.8\right)^{6} \left(\tmp{u} - 1.81\right)"
    interval = "[0, 2]"
    summary = (
        "A function that touches 0 at a root of multiplicity 6, 0.01 below a simple root where the slope is only "
        "$10^{-12}$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
