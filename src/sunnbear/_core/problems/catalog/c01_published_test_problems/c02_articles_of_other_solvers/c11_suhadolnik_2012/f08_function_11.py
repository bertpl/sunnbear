"""This module holds a formula of Suhadolnik (2012).

The formula comes from the row with the key ``11`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Suhadolnik2012Function11(Formula):
    """This formula comes from Suhadolnik (2012).

    The survey writes the source's function as ``atan(x) - 1``; the formula's intervals are `[1, 8]`; `[0, 9]` (Fig. 1,
    2).

    The article prints `arctan`.
    """

    number = (1, 2, 11, 8)
    name = "Function 11"
    stable_id = "wco315c1"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return math.atan(x) - 1

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((1.0, 8.0, 10.0), (0.0, 9.0, 10.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 1.0, "b": 8.0, "c_scale": 10.0}, x=3.1, c=0.0, expected=0.2587542052323633),
        FormulaTestCase.value(
            params={"a": 1.0, "b": 8.0, "c_scale": 10.0}, x=3.1, c=0.175, expected=-0.0667524713437961
        ),
        FormulaTestCase.value(params={"a": 0.0, "b": 9.0, "c_scale": 10.0}, x=2.7, c=0.0, expected=0.21609067478395633),
        FormulaTestCase.interval_bounds(params={"a": 1.0, "b": 8.0, "c_scale": 10.0}, expected=(1.0, 8.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 9.0, "c_scale": 10.0}, expected=(0.0, 9.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Suhadolnik2012Function11Presentation(FormulaPresentation, formula=Suhadolnik2012Function11):
    """This class declares what a reader sees of `Suhadolnik2012Function11`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Table 1, function 11"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\arctan{\left(\tmp{u} \right)} - 1"
    interval = r"[\param{a}, \param{b}]"
    summary = "An arctangent with 1 root and a slope that falls from 0.29 at that root to below 0.02 at 5.5 above it."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
