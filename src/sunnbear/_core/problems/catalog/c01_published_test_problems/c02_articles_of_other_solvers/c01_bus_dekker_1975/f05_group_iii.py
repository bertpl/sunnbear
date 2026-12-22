"""This module holds a formula of Bus, Dekker (1975).

The formula comes from the row with the key ``III`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class BusDekker1975GroupIii(Formula):
    """This formula comes from Bus, Dekker (1975).

    The survey writes the source's function as ``x^n``, with the parameters ``n = 3, 5, 7, 9, 19, 25``; the formula's
    interval is ``[-1, 10]``.

    Group III: a zero of multiplicity `n` at 0.
    """

    number = (1, 2, 1, 5)
    name = "Group III"
    stable_id = "eo8g265l"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**n

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 10.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("n",),
                rows=((3.0,), (5.0,), (7.0,), (9.0,), (19.0,), (25.0,)),
                summary="The published parameter values.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"n": 3.0}, x=2.3, c=0.0, expected=12.166999999999998),
        FormulaTestCase.value(params={"n": 3.0}, x=2.3, c=0.275, expected=-0.09112500000000011),
        FormulaTestCase.value(params={"n": 5.0}, x=2.3, c=0.0, expected=64.36342999999998),
        FormulaTestCase.value(params={"n": 7.0}, x=2.3, c=0.0, expected=340.48254469999983),
        FormulaTestCase.value(params={"n": 9.0}, x=2.3, c=0.0, expected=1801.1526614629988),
        FormulaTestCase.value(params={"n": 19.0}, x=2.3, c=0.0, expected=7461547.09275906),
        FormulaTestCase.value(params={"n": 25.0}, x=2.3, c=0.0, expected=1104576757.1919525),
        FormulaTestCase.interval_bounds(params={"n": 3.0}, expected=(-1.0, 10.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BusDekker1975GroupIiiPresentation(FormulaPresentation, formula=BusDekker1975GroupIii):
    """This class declares what a reader sees of `BusDekker1975GroupIii`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    location_in_publication = "Group III"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{\param{n}}"
    interval = "[-1, 10]"
    summary = "An odd power, below 0.01 in magnitude within 0.2 of its root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
