"""This module holds a formula of Süli, Mayers (2003).

The formula comes from the row with the key ``Example 1.7; Table 1.3; Exercises 1.3, 1.4`` in the survey of published
test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class SuliMayers2003Example17(Formula):
    """This formula comes from Süli, Mayers (2003).

    The survey writes the source's function as ``exp(x) - x - 2``; the formula's intervals are `(1, 2)`; `(-2, -1)`.

    1 root in each interval. Fixed-point forms `x = log(x + 2)` (eq. (1.17), converges to the positive root), `x =
    exp(x) - 2` (to the negative root) and `x = x*(exp(x) - x)/2` (to neither). Table 1.3: secant from `x0 = 1, x1 = 3`
    and Newton from `x0 = 1`, both to 1.146193. Exercise 1.3: Newton from `x0 = 100` and `x0 = -100`. Exercise 1.4: the
    iteration `x_{k+1} = x_k - f(x_k)^2/(f(x_k + f(x_k)) - f(x_k))` from `x0 = 1, 10, -10`.
    """

    number = (1, 4, 3, 4)
    name = "Example 1.7"
    stable_id = "hs94iz2v"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return math.exp(x) - x - 2

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((1.0, 2.0, 1.0), (-2.0, -1.0, 1.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": 1.0, "b": 2.0, "c_scale": 1.0}, x=1.3, c=0.0, expected=0.36929666761924435),
        FormulaTestCase.value(
            params={"a": 1.0, "b": 2.0, "c_scale": 1.0}, x=1.3, c=0.25, expected=-0.19234888193683614
        ),
        FormulaTestCase.value(
            params={"a": -2.0, "b": -1.0, "c_scale": 1.0}, x=-1.7, c=0.0, expected=-0.11731647594726538
        ),
        FormulaTestCase.interval_bounds(params={"a": 1.0, "b": 2.0, "c_scale": 1.0}, expected=(1.0, 2.0)),
        FormulaTestCase.interval_bounds(params={"a": -2.0, "b": -1.0, "c_scale": 1.0}, expected=(-2.0, -1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SuliMayers2003Example17Presentation(FormulaPresentation, formula=SuliMayers2003Example17):
    """This class declares what a reader sees of `SuliMayers2003Example17`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Example 1.7; Table 1.3; Exercises 1.3, 1.4"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"e^{\tmp{u}} - \tmp{u} - 2"
    interval = r"[\param{a}, \param{b}]"
    summary = "A function decreasing on the lower interval and increasing on the upper one, with 1 simple root on each."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
