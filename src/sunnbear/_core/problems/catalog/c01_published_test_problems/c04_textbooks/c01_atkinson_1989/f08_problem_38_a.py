"""This module holds a formula of Atkinson (1989).

The formula comes from the row with the key ``P38(a)`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Atkinson1989Problem38A(Formula):
    """This formula comes from Atkinson (1989).

    The survey writes the source's function as ``x^4 - 5.7*x^3 - 0.47*x^2 + 29.865*x - 26.1602``; the formula's interval
    is ``[-3, 5]``.

    Evaluated in single and double precision, in steps of `h = 0.1`, to measure the noise; P41 finds the roots with a
    polynomial package.
    """

    number = (1, 4, 1, 8)
    name = "Problem 38(a)"
    stable_id = "w9n3w1es"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**4 - 5.7 * x**3 - 0.47 * x**2 + 29.865 * x - 26.1602

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-3.0, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.6, c=0.0, expected=-42.8876),
        FormulaTestCase.value(params={}, x=-0.6, c=0.2, expected=38.89440000000001),
        FormulaTestCase.interval_bounds(params={}, expected=(-3.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Atkinson1989Problem38APresentation(FormulaPresentation, formula=Atkinson1989Problem38A):
    """This class declares what a reader sees of `Atkinson1989Problem38A`."""

    param_presentations = ()
    location_in_publication = "Problem 38(a)"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{4} - 5.7 \tmp{u}^{3} - 0.47 \tmp{u}^{2} + 29.865 \tmp{u} - 26.1602"
    interval = "[-3, 5]"
    summary = "A quartic, positive at both bounds, with 4 simple roots on the interval."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
