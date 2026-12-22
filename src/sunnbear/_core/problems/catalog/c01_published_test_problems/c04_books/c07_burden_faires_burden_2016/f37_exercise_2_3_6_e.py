"""This module holds a formula of Burden, Faires, Burden (2016).

The formula comes from the row with the key ``2.3-6(e)`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class BurdenFairesBurden2016Exercise236E(Formula):
    """This formula comes from Burden, Faires, Burden (2016).

    The survey writes the source's function as ``exp(x) - 3*x^2``; the formula's intervals are `[0, 1]`; `[3, 5]`.

    As 2.3-6(a). 2.4-2(d) is its cube, and 2.2-14(c) its negative.
    """

    number = (1, 4, 7, 37)
    name = "Exercise 2.3-6(e)"
    stable_id = "zi4d46ak"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return math.exp(x) - 3 * x**2

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"), rows=((0.0, 1.0, 1.0), (3.0, 5.0, 1.0)), summary="The published intervals."
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 0.0, "b": 1.0, "c_scale": 1.0}, x=0.3, c=0.0, expected=1.0798588075760032),
        FormulaTestCase.value(params={"a": 0.0, "b": 1.0, "c_scale": 1.0}, x=0.3, c=0.25, expected=1.043771096376024),
        FormulaTestCase.value(params={"a": 3.0, "b": 5.0, "c_scale": 1.0}, x=3.6, c=0.0, expected=-2.2817655563220107),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 1.0, "c_scale": 1.0}, expected=(0.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"a": 3.0, "b": 5.0, "c_scale": 1.0}, expected=(3.0, 5.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class BurdenFairesBurden2016Exercise236EPresentation(FormulaPresentation, formula=BurdenFairesBurden2016Exercise236E):
    """This class declares what a reader sees of `BurdenFairesBurden2016Exercise236E`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Exercise 2.3-6(e)"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"e^{\tmp{u}} - 3 \tmp{u}^{2}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A function with 3 real roots, 1 on each published interval, and exponential growth above the largest root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
