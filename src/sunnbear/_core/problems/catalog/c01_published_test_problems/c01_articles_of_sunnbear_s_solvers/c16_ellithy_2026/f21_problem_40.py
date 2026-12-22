"""This module holds a formula of Ellithy (2026).

The formula comes from the row with the key ``40`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ellithy2026Problem40(Formula):
    """This formula comes from Ellithy (2026).

    The survey writes the source's function as ``x^5 - 3*x^4 + 2*x^3 - x + 0.1``; the formula's interval is ``[-1, 3]``.
    """

    number = (1, 1, 16, 21)
    name = "Problem 40"
    stable_id = "ss2u9eme"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**5 - 3 * x**4 + 2 * x**3 - x + 0.1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.2, c=0.0, expected=-0.08848),
        FormulaTestCase.value(params={}, x=0.2, c=0.1, expected=-1.6804800000000004),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ellithy2026Problem40Presentation(FormulaPresentation, formula=Ellithy2026Problem40):
    """This class declares what a reader sees of `Ellithy2026Problem40`."""

    param_presentations = ()
    location_in_publication = "dataset.json, problem 40"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{5} - 3 \tmp{u}^{4} + 2 \tmp{u}^{3} - \tmp{u} + 0.1"
    interval = "[-1, 3]"
    summary = "A quintic with 3 simple roots, the lower 2 on either side of a maximum of 0.32."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
