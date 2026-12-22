"""This module holds a formula of Sabharwal (2019).

The formula comes from the row with the key ``T2.4`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Sabharwal2019Function4(Formula):
    """This formula comes from Sabharwal (2019).

    The survey writes the source's function as ``x^2 - x - 2``; the formula's interval is ``[1, 4]``.

    The article's only results for a function of Table 2: Tables 1 and 3–7 and Figures 5–9 compare 5 methods on this
    function, with tolerance `0.00001`; Newton's method starts from `x0 = 1`, the secant method from `1` and `4`.
    """

    number = (1, 2, 12, 6)
    name = "Function 4"
    stable_id = "plys5awg"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return x**2 - x - 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (1.0, 4.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.9, c=0.0, expected=-0.29000000000000026),
        FormulaTestCase.value(params={}, x=1.9, c=0.75, expected=-1.8275000000000001),
        FormulaTestCase.interval_bounds(params={}, expected=(1.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Sabharwal2019Function4Presentation(FormulaPresentation, formula=Sabharwal2019Function4):
    """This class declares what a reader sees of `Sabharwal2019Function4`."""

    param_presentations = ()
    location_in_publication = "Table 2, function 4"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = r"\tmp{u}^{2} - \tmp{u} - 2"
    interval = "[1, 4]"
    summary = (
        r"A quadratic that factors as $(\tmp{u} - 2)(\tmp{u} + 1)$, with only the quadratic's upper root on the "
        r"interval."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
