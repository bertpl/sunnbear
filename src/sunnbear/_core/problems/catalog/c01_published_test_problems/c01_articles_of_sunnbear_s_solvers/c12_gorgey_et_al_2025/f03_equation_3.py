"""This module holds a formula of Gorgey et al. (2025).

The formula comes from the row with the key ``Equation 3`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class GorgeyEtAl2025Equation3(Formula):
    """This formula comes from Gorgey et al. (2025).

    The survey writes the source's function as ``(sin(x) - x/4)^3``; the formula's intervals are `[-1, 2]`; `[-0.5, 1]`
    (the text below Table 4).

    Root found: `0`; Figure 3 also shows the roots `-2.47458` and `2.47458`, and the line under Figure 3 misprints the
    second as `2.48458`. Table 4's results for bisection, the secant method, Newton-Raphson from `-0.5` and Ridders'
    method reproduce on `[-0.5, 1]`, not on `[-1, 2]`.
    """

    number = (1, 1, 12, 3)
    name = "Equation 3"
    stable_id = "cjk88gmq"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return (math.sin(x) - x / 4) ** 3

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-1.0, 2.0, 1.0), (-0.5, 1.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(
            params={"a": -1.0, "b": 2.0, "c_scale": 1.0}, x=-0.1, c=0.0, expected=-0.0004190701450455845
        ),
        FormulaTestCase.value(
            params={"a": -1.0, "b": 2.0, "c_scale": 1.0}, x=-0.1, c=0.75, expected=-0.15639950620951584
        ),
        FormulaTestCase.value(
            params={"a": -0.5, "b": 1.0, "c_scale": 1.0}, x=-0.05, c=0.0, expected=-5.264654416755481e-05
        ),
        FormulaTestCase.interval_bounds(params={"a": -1.0, "b": 2.0, "c_scale": 1.0}, expected=(-1.0, 2.0)),
        FormulaTestCase.interval_bounds(params={"a": -0.5, "b": 1.0, "c_scale": 1.0}, expected=(-0.5, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class GorgeyEtAl2025Equation3Presentation(FormulaPresentation, formula=GorgeyEtAl2025Equation3):
    """This class declares what a reader sees of `GorgeyEtAl2025Equation3`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Equation 3"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\left(\sin{\left(\tmp{u} \right)} - \frac{\tmp{u}}{4}\right)^{3}"
    interval = r"[\param{a}, \param{b}]"
    summary = (
        "A function with a triple root, near which it is flat, and a local extremum 1.32 to either side of that root."
    )
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
