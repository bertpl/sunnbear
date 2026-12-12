"""This module holds a formula of Oliveira, Takahashi (2021).

The formula comes from the row with the key ``2.2`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import (
    UNDECLARED_SHIFT_AMOUNT,
    Formula,
    FormulaPresentation,
    FormulaTestCase,
    ParamRecipe,
    ShiftsXOrY,
)


class OliveiraTakahashi2021IllBehavedFunction2(Formula):
    """This formula comes from Oliveira, Takahashi (2021).

    The survey writes the source's function as ``exp(x)*(x*10^6 - 1)^3``; the formula's interval is ``[-1, 1]``.
    """

    number = (1, 1, 9, 13)
    name = "Ill-behaved function 2"
    params = ()
    location_in_publication = "Table 1, ill-behaved function 2"
    presentation = FormulaPresentation(
        definitions=((r"\tmp{u}", r"\x - \c"),),
        expression=r"e^{\tmp{u}} \left(\tmp{u} \cdot 10^{6} - 1\right)^{3}",
        interval="[-1, 1]",
        summary=(
            r"An exponential times a cube, with a triple root just above $\x = \c$ and a magnitude above $10^{17}$ at"
            r" a distance of 1 from that root."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=UNDECLARED_SHIFT_AMOUNT)

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.exp(x) * (x * 10**6 - 1) ** 3

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=-4.29008047007074e16),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=-2.9639026991626765e17),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )
