"""This module holds a formula of Norton (1985).

The formula comes from the row with the key ``5`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Norton1985Function5(Formula):
    """This formula comes from Norton (1985).

    The survey writes the source's function as ``(1 + (1 - n)^4)*x - (1 - n*x)^4``, with the parameters ``n = 2, 5, 10,
    20``; the formula's interval is ``[0, 1]``.

    Group I; the article: 1 turning point and 1 inflection point in `[0, 1]`.
    """

    number = (1, 2, 2, 2)
    name = "Function 5"
    stable_id = "eqy4b63n"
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
                names=("n",), rows=((2.0,), (5.0,), (10.0,), (20.0,)), summary="The published parameter values."
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"n": 2.0}, x=0.3, c=0.0, expected=0.5744),
        FormulaTestCase.value(params={"n": 2.0}, x=0.3, c=0.25, expected=-0.5561),
        FormulaTestCase.value(params={"n": 5.0}, x=0.3, c=0.0, expected=77.0375),
        FormulaTestCase.value(params={"n": 10.0}, x=0.3, c=0.0, expected=1952.6),
        FormulaTestCase.value(params={"n": 20.0}, x=0.3, c=0.0, expected=38471.6),
        FormulaTestCase.interval_bounds(params={"n": 2.0}, expected=(0.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Norton1985Function5Presentation(FormulaPresentation, formula=Norton1985Function5):
    """This class declares what a reader sees of `Norton1985Function5`."""

    param_presentations = (ParamPresentation("n", latex_symbol="n"),)
    location_in_publication = "Section 4, function 5"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\left(1 + \left(1 - \param{n}\right)^{4}\right) \tmp{u} - \left(1 - \param{n} " r"\tmp{u}\right)^{4}"
    interval = "[0, 1]"
    summary = (
        r"A quartic whose 1 root on the interval lies less than $2 \cdot 10^{-4}$ above $\x = \c$ for $\param{n} "
        r"\geq 10$, with a slope above 6000 at that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
