"""This module holds a formula of Bus, Dekker (1975).

The formula comes from the row with the key ``I.4`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class BusDekker1975Function4(Formula):
    """This formula comes from Bus, Dekker (1975).

    The survey writes the source's function as ``x^2 - (1 - x)^n``, with the parameters ``n = 1, 5, 10``; the formula's
    interval is ``[0, 1]``.

    The article: 1 inflection point in `[0, 1]`.
    """

    number = (1, 2, 1, 3)
    name = "Function 4"
    stable_id = "zgk64oac"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**2 - (1 - x) ** n

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (ParamTable(names=("n",), rows=((1.0,), (5.0,), (10.0,)), summary="The published parameter values."),)

    test_cases = (
        FormulaTestCase.value(params={"n": 1.0}, x=0.3, c=0.0, expected=-0.61),
        FormulaTestCase.value(params={"n": 1.0}, x=0.3, c=0.25, expected=-0.9475),
        FormulaTestCase.value(params={"n": 5.0}, x=0.3, c=0.0, expected=-0.07807000000000001),
        FormulaTestCase.value(params={"n": 10.0}, x=0.3, c=0.0, expected=0.06175247509999999),
        FormulaTestCase.interval_bounds(params={"n": 1.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BusDekker1975Function4Presentation(FormulaPresentation, formula=BusDekker1975Function4):
    """This class declares what a reader sees of `BusDekker1975Function4`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    location_in_publication = "Group I, function 4"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{2} - \left(1 - \tmp{u}\right)^{\param{n}}"
    interval = "[0, 1]"
    summary = (
        r"An increasing polynomial with 1 simple root, convex at $\param{n} = 1$, and for larger $\param{n}$ "
        r"concave below an inflection point that lies above the root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
