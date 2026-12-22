"""This module holds a formula of Sabharwal (2019).

The formula comes from the row with the key ``T2.11`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Sabharwal2019Function11(Formula):
    """This formula comes from Sabharwal (2019).

    The survey writes the source's function as ``4*x^4 + 3*x^3 + 2*x^2 + x + 1``; the formula's interval is ``[-6, 0]``.

    No real root: the polynomial is positive for every `x`.
    """

    number = (1, 2, 12, 11)
    name = "Function 11"
    stable_id = "ec0mnxlb"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return 4 * x**4 + 3 * x**3 + 2 * x**2 + x + 1

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-6.0, 0.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-4.2, c=0.0, expected=1054.4944000000003),
        FormulaTestCase.value(params={}, x=-4.2, c=0.15, expected=3727.1014000000005),
        FormulaTestCase.interval_bounds(params={}, expected=(-6.0, 0.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Sabharwal2019Function11Presentation(FormulaPresentation, formula=Sabharwal2019Function11):
    """This class declares what a reader sees of `Sabharwal2019Function11`."""

    param_presentations = ()
    location_in_publication = "Table 2, function 11"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"4 \tmp{u}^{4} + 3 \tmp{u}^{3} + 2 \tmp{u}^{2} + \tmp{u} + 1"
    interval = "[-6, 0]"
    summary = "A quartic with no real root and a positive minimum of 0.83."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
