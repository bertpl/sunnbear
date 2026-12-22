"""This module holds a formula of Suhadolnik (2012).

The formula comes from the row with the key ``14`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Suhadolnik2012Function14(Formula):
    """This formula comes from Suhadolnik (2012).

    The survey writes the source's function as ``x^3 - 1``; the formula's interval is ``[.1, 1.5]``.
    """

    number = (1, 2, 11, 11)
    name = "Function 14"
    stable_id = "bqaz3t6u"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**3 - 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.1, 1.5)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.52, c=0.0, expected=-0.8593919999999999),
        FormulaTestCase.value(params={}, x=0.52, c=0.35, expected=-0.9950869999999999),
        FormulaTestCase.interval_bounds(params={}, expected=(0.1, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Suhadolnik2012Function14Presentation(FormulaPresentation, formula=Suhadolnik2012Function14):
    """This class declares what a reader sees of `Suhadolnik2012Function14`."""

    param_presentations = ()
    location_in_publication = "Table 1, function 14"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{3} - 1"
    interval = "[0.1, 1.5]"
    summary = "A cubic with 1 simple root and a slope that falls to 0 at the inflection point, 1 below that root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
