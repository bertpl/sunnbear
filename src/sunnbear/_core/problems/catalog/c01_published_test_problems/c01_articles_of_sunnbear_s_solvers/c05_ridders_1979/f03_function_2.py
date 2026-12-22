"""This module holds a formula of Ridders (1979).

The formula comes from the row with the key ``III.2`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Ridders1979Function2(Formula):
    """This formula comes from Ridders (1979).

    The survey writes the source's function as ``tan(x)^tan(x) - 10^3``; the formula's intervals are `[1.3, 1.4]`; `[0,
    1.5]`.

    Last printed iterate: `1.354710442`.
    """

    number = (1, 1, 5, 3)
    name = "Function 2"
    stable_id = "zug7fl3b"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return math.tan(x) ** math.tan(x) - 10**3

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"), rows=((1.3, 1.4, 0.1), (0.0, 1.5, 1.0)), summary="The published intervals."
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 1.3, "b": 1.4, "c_scale": 0.1}, x=1.33, c=0.0, expected=-695.5887196520625),
        FormulaTestCase.value(params={"a": 1.3, "b": 1.4, "c_scale": 0.1}, x=1.33, c=0.25, expected=-880.9903886606878),
        FormulaTestCase.value(params={"a": 0.0, "b": 1.5, "c_scale": 1.0}, x=0.45, c=0.0, expected=-999.2963560197811),
        FormulaTestCase.interval_bounds(params={"a": 1.3, "b": 1.4, "c_scale": 0.1}, expected=(1.3, 1.4)),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 1.5, "c_scale": 1.0}, expected=(0.0, 1.5)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Ridders1979Function2Presentation(FormulaPresentation, formula=Ridders1979Function2):
    """This class declares what a reader sees of `Ridders1979Function2`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Section III, function 2"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\tan^{\tan{\left(\tmp{u} \right)}}{\left(\tmp{u} \right)} - 10^{3}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A function within 1% of $-1000$ until 0.2 below its 1 root, then rising steeply through that root toward a"
        " pole 0.22 above the root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
