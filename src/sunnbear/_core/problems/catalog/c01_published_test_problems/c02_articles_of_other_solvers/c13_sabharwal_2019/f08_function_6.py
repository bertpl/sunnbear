"""This module holds a formula of Sabharwal (2019).

The formula comes from the row with the key ``T2.6`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Sabharwal2019Function6(Formula):
    """This formula comes from Sabharwal (2019).

    The survey writes the source's function as ``x^2 + 5*x + 2``; the formula's interval is ``[-6, 0]``.

    No sign change on `[-6, 0]`, which holds both roots, `(-5 - sqrt(17))/2` and `(-5 + sqrt(17))/2`.
    """

    number = (1, 2, 13, 8)
    name = "Function 6"
    stable_id = "smqb0nm6"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**2 + 5 * x + 2

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-6.0, 0.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-4.2, c=0.0, expected=-1.3599999999999994),
        FormulaTestCase.value(params={}, x=-4.2, c=0.15, expected=5.990000000000001),
        FormulaTestCase.interval_bounds(params={}, expected=(-6.0, 0.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Sabharwal2019Function6Presentation(FormulaPresentation, formula=Sabharwal2019Function6):
    """This class declares what a reader sees of `Sabharwal2019Function6`."""

    param_presentations = ()
    location_in_publication = "Table 2, function 6"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{2} + 5 \tmp{u} + 2"
    interval = "[-6, 0]"
    summary = (
        "A parabola with both of its simple roots on the interval, so that the parabola is positive at both bounds."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
