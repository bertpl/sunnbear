"""This module holds a formula of Ridders (1979).

The formula comes from the row with the key ``I`` in the survey of published test problems.
"""

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class Ridders1979SectionI(Formula):
    """This formula comes from Ridders (1979).

    The survey writes the source's function as ``x^3 - x - 5``; the formula's interval is ``[-1, 3]``.

    Printed root: `1.904160859...`.
    """

    number = (1, 1, 5, 1)
    name = "Section I"
    stable_id = "w1c8ex8b"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 10.0 * c
        return x**3 - x - 5

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 3.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=0.2, c=0.0, expected=-5.192),
        FormulaTestCase.value(params={}, x=0.2, c=0.1, expected=-4.712),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 3.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ridders1979SectionIPresentation(FormulaPresentation, formula=Ridders1979SectionI):
    """This class declares what a reader sees of `Ridders1979SectionI`."""

    param_presentations = ()
    location_in_publication = "Section I"
    definitions = ((r"\tmp{u}", r"\x - 10 \c"),)
    expression = r"\tmp{u}^{3} - \tmp{u} - 5"
    interval = "[-1, 3]"
    summary = (
        "A cubic with 1 root, and below that root a local maximum and a local minimum, both with values below $-4$."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=10.0)
