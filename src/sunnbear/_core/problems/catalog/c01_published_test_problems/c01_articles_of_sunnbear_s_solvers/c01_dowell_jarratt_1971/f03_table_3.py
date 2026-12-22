"""This module holds a formula of Dowell, Jarratt (1971).

The formula comes from the row with the key ``Table 3`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class DowellJarratt1971Table3(Formula):
    """This formula comes from Dowell, Jarratt (1971).

    The survey writes the source's function as ``(1 + (1 - n)^2)*x - (1 - n*x)^2``, with the parameters ``n = 2, 5, 15,
    20``; the formula's interval is ``[0, 1]``.

    The caption says the function has 1 turning point on `[0, 1]`.
    """

    number = (1, 1, 1, 3)
    name = "Table 3"
    stable_id = "rd9hr3w2"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (1 + (1 - n) ** 2) * x - (1 - n * x) ** 2

    def interval_bounds(self, n: float) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("n",), rows=((2.0,), (5.0,), (15.0,), (20.0,)), summary="The published parameter values."
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0}, x=0.3, c=0.0, expected=0.43999999999999995),
        FormulaTestCase.value(params={"n": 2.0}, x=0.3, c=0.25, expected=-0.7100000000000001),
        FormulaTestCase.value(params={"n": 5.0}, x=0.3, c=0.0, expected=4.85),
        FormulaTestCase.value(params={"n": 15.0}, x=0.3, c=0.0, expected=46.85),
        FormulaTestCase.value(params={"n": 20.0}, x=0.3, c=0.0, expected=83.6),
        FormulaTestCase.interval_bounds(params={"n": 2.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DowellJarratt1971Table3Presentation(FormulaPresentation, formula=DowellJarratt1971Table3):
    """This class declares what a reader sees of `DowellJarratt1971Table3`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    location_in_publication = "Table 3"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(1 + \left(1 - \param{n}\right)^{2}\right) \tmp{u} - \left(1 - \param{n} " r"\tmp{u}\right)^{2}"
    interval = "[0, 1]"
    summary = (
        r"A concave parabola whose maximum grows about as $\param{n}^2/4$, and whose lower root, the only one on "
        r"the interval, approaches $\x = \c$ as $\param{n}$ grows."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
