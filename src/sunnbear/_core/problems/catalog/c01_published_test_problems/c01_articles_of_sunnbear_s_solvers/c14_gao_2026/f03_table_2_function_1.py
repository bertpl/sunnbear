"""This module holds a formula of Gao (2026).

The formula comes from the row with the key ``T2.1`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Gao2026Table2Function1(Formula):
    """This formula comes from Gao (2026).

    The survey writes the source's function as ``x^5``; the formula's interval is ``[-1, 3]``.

    Vanishing derivative at the root. Also named in the introduction.
    """

    number = (1, 1, 14, 3)
    name = "Table 2, function 1"
    stable_id = "x9jonug4"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**5

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.2, c=0.0, expected=0.0003200000000000001),
        FormulaTestCase.value(params={}, x=0.2, c=0.1, expected=-0.3276800000000001),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Gao2026Table2Function1Presentation(FormulaPresentation, formula=Gao2026Table2Function1):
    """This class declares what a reader sees of `Gao2026Table2Function1`."""

    param_presentations = ()
    location_in_publication = "Table 2, function 1"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{5}"
    interval = "[-1, 3]"
    summary = "A 5th power, below $10^{-4}$ in magnitude within 0.15 of its root."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
