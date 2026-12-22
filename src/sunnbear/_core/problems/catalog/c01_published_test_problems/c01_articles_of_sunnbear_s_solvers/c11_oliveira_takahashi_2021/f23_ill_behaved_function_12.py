"""This module holds a formula of Oliveira, Takahashi (2021).

The formula comes from the row with the key ``2.12`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe
from sunnbear._core.problems.presentation import FormulaPresentation, ShiftsXOrY


class OliveiraTakahashi2021IllBehavedFunction12(Formula):
    """This formula comes from Oliveira, Takahashi (2021).

    The survey writes the source's function as ``(202*x - 2*floor((2*x + 10^-2)/(2*10^-2)) - 1/10)^3``; the formula's
    interval is ``[-1, 1]``.
    """

    number = (1, 1, 11, 23)
    name = "Ill-behaved function 12"
    stable_id = "wnorz911"
    param_names = ()

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return (202 * x - 2 * math.floor((2 * x + 10**-2) / (2 * 10**-2)) - 1 / 10) ** 3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=-0.7290000000000109),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=-6.859000000000049),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class OliveiraTakahashi2021IllBehavedFunction12Presentation(
    FormulaPresentation, formula=OliveiraTakahashi2021IllBehavedFunction12
):
    """This class declares what a reader sees of `OliveiraTakahashi2021IllBehavedFunction12`."""

    param_presentations = ()
    location_in_publication = "Table 1, ill-behaved function 12"
    definitions = ((r"\tmp{u}", r"\x - \c"),)
    expression = (
        r"\left(202 \tmp{u} - 2 \left\lfloor{\frac{2 \tmp{u} + \frac{1}{10^{2}}}{2 "
        r"\frac{1}{10^{2}}}}\right\rfloor - \frac{1}{10}\right)^{3}"
    )
    interval = "[-1, 1]"
    summary = (
        "The cube of a sawtooth on a rising line, with 101 triple roots and 100 jumps across 0 on a band about 1 wide."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
