"""This module holds a formula of Epperson (2013).

The formula comes from the row with the key ``3.1-14(a)`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Epperson2013Exercise3114A(Formula):
    """This formula comes from Epperson (2013).

    The survey writes the source's function as ``1/(x^2 + 1)``; the formula's interval is ``[0, 5]``.

    No root. Bisection and regula falsi, with a comment on their behavior.
    """

    number = (1, 4, 5, 10)
    name = "Exercise 3.1-14(a)"
    stable_id = "h38d5zjk"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return 1 / (x**2 + 1)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (0.0, 5.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=1.5, c=0.0, expected=0.3076923076923077),
        FormulaTestCase.value(params={}, x=1.5, c=0.125, expected=0.9411764705882353),
        FormulaTestCase.interval_bounds(params={}, expected=(0.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Epperson2013Exercise3114APresentation(FormulaPresentation, formula=Epperson2013Exercise3114A):
    """This class declares what a reader sees of `Epperson2013Exercise3114A`."""

    param_presentations = ()
    location_in_publication = "Exercise 3.1-14(a)"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\frac{1}{\tmp{u}^{2} + 1}"
    interval = "[0, 5]"
    summary = r"A positive, bell-shaped function with no real root and its maximum at $\x = 10 \c$."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
