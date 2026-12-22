"""This module holds a formula of Dowell, Jarratt (1971).

The formula comes from the row with the key ``Table 5`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class DowellJarratt1971Table5(Formula):
    """This formula comes from Dowell, Jarratt (1971).

    The survey writes the source's function as ``(1 + (1 - n)^4)*x - (1 - n*x)^4``, with the parameters ``n = 2, 5, 15,
    20``; the formula's interval is ``[0, 1]``.

    The caption says the function has 1 turning point and 1 inflection point on `[0, 1]`.
    """

    number = (1, 1, 1, 5)
    name = "Table 5"
    stable_id = "d9ce7jif"
    param_names = ("n",)

    @staticmethod
    def parametrized_fun(x: float, c: float, n: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (1 + (1 - n) ** 4) * x - (1 - n * x) ** 4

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
        FormulaTestCase.value(params={"n": 2.0}, x=0.3, c=0.0, expected=0.5744),
        FormulaTestCase.value(params={"n": 2.0}, x=0.3, c=0.25, expected=-0.5561),
        FormulaTestCase.value(params={"n": 5.0}, x=0.3, c=0.0, expected=77.0375),
        FormulaTestCase.value(params={"n": 15.0}, x=0.3, c=0.0, expected=11375.0375),
        FormulaTestCase.value(params={"n": 20.0}, x=0.3, c=0.0, expected=38471.6),
        FormulaTestCase.interval_bounds(params={"n": 2.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class DowellJarratt1971Table5Presentation(FormulaPresentation, formula=DowellJarratt1971Table5):
    """This class declares what a reader sees of `DowellJarratt1971Table5`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    location_in_publication = "Table 5"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(1 + \left(1 - \param{n}\right)^{4}\right) \tmp{u} - \left(1 - \param{n} " r"\tmp{u}\right)^{4}"
    interval = "[0, 1]"
    summary = (
        r"A quartic whose maximum exceeds $10^4$ for $\param{n} \ge 15$, and whose 1 root on the interval then lies"
        r" within $3 \cdot 10^{-5}$ above $\x = \c$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
