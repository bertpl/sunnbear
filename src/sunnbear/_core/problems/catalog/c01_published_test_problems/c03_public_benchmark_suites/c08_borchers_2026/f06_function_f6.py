"""This module holds a formula of Borchers (2026).

The formula comes from the row with the key ``f6`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class Borchers2026FunctionF6(Formula):
    """This formula comes from Borchers (2026).

    The survey writes the source's function as ``(x - 1)*exp(-9*x) + x^9``; the formula's intervals are ``[-0.8, 1.6],
    [-1.4, 1.0]``.

    Printed root: `0.5367416626`; section 5.6 gives [-0.8, 1.6]; §5.1.1 solves it on [-1.4, 1.0] with `brentDekker`, and
    §5.1.2 with `ridders`
    """

    number = (1, 3, 8, 6)
    name = "Function f6"
    stable_id = "teur2pmr"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return (x - 1) * math.exp(-9 * x) + x**9

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-0.8, 1.6, 1.0), (-1.4, 1.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"a": -0.8, "b": 1.6, "c_scale": 1.0}, x=-0.08, c=0.0, expected=-2.2187878676296164
        ),
        FormulaTestCase.value(
            params={"a": -0.8, "b": 1.6, "c_scale": 1.0}, x=-0.08, c=0.6, expected=-764.2037738594979
        ),
        FormulaTestCase.value(
            params={"a": -1.4, "b": 1.0, "c_scale": 1.0}, x=-0.68, c=0.0, expected=-764.2037738594987
        ),
        FormulaTestCase.interval_bounds(params={"a": -0.8, "b": 1.6, "c_scale": 1.0}, expected=(-0.8, 1.6)),
        FormulaTestCase.interval_bounds(params={"a": -1.4, "b": 1.0, "c_scale": 1.0}, expected=(-1.4, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class Borchers2026FunctionF6Presentation(FormulaPresentation, formula=Borchers2026FunctionF6):
    """This class declares what a reader sees of `Borchers2026FunctionF6`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "§5.6, f6"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\left(\tmp{u} - 1\right) e^{- 9 \tmp{u}} + \tmp{u}^{9}"
    interval = r"[\param{a}, \param{b}]"
    summary = "A function with 1 root on a flat stretch, falling steeply below that stretch."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
