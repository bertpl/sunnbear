"""This module holds a formula of Oliveira, Takahashi (2021).

The formula comes from the row with the key ``1.2`` in the survey of published test problems.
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


class OliveiraTakahashi2021WellBehavedFunction2(Formula):
    """This formula comes from Oliveira, Takahashi (2021).

    The survey writes the source's function as ``tan(x - 1/10)``; the formula's interval is ``[-1, 1]``.
    """

    number = (1, 1, 9, 1)
    name = "Well-behaved function 2"
    params = ()
    location_in_publication = "Table 1, well-behaved function 2"
    presentation = FormulaPresentation(
        definitions=((r"\tmp{u}", r"\x - \c"),),
        expression=r"\tan{\left(\tmp{u} - \frac{1}{10} \right)}",
        interval="[-1, 1]",
        summary=(
            "An increasing tangent with 1 simple root midway between 2 poles, one below the lower bound and one above "
            "the upper bound."
        ),
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=UNDECLARED_SHIFT_AMOUNT)

    @staticmethod
    def parametrized_fun(x: float, c: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - 1.0 * c
        return math.tan(x - 1 / 10)

    def interval_bounds(self) -> tuple[float, float]:
        """Return the formula's interval."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return no recipe, since the published function has no parameters."""
        return ()

    test_cases = (
        FormulaTestCase.value(params={}, x=-0.4, c=0.0, expected=-0.5463024898437906),
        FormulaTestCase.value(params={}, x=-0.4, c=0.5, expected=-1.5574077246549023),
        FormulaTestCase.interval_bounds(params={}, expected=(-1.0, 1.0)),
    )
