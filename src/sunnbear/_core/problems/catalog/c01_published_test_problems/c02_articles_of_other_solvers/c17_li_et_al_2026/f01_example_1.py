"""This module holds a formula of Li et al. (2026).

The formula comes from the row with the key ``Ex. 1`` in the survey of published test problems.
"""

import math

from sunnbear._core.problems.core import Formula, FormulaTestCase, ParamRecipe, ParamTable
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class LiEtAl2026Example1(Formula):
    """This formula comes from Li et al. (2026).

    The survey writes the source's function as ``cos(0.5*pi*x) - x``; the formula's intervals are `x` in R; starting
    values `x(0) = -1, 2`; `[-2, 1]` (Figure 1(a)); `[0, 4]` (Figure 1(b)).

    Stated root `0.594612`. Table 1, Fig. 1.
    """

    number = (1, 2, 17, 1)
    name = "Example 1"
    stable_id = "xkfe92cs"
    param_names = ("a", "b", "c_scale")

    @staticmethod
    def parametrized_fun(x: float, c: float, a: float, b: float, c_scale: float) -> float:
        """Evaluate the published function at ``x - c_scale*c``; category 1 states the rule for ``c_scale``."""
        x = x - c_scale * c
        return math.cos(0.5 * math.pi * x) - x

    def interval_bounds(self, a: float, b: float, c_scale: float) -> tuple[float, float]:
        """Return the interval of the tuple, its parameters ``a`` and ``b``."""
        return (a, b)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the published parameter values."""
        return (
            ParamTable(
                names=("a", "b", "c_scale"),
                rows=((-2.0, 1.0, 1.0), (0.0, 4.0, 10.0)),
                summary="The published intervals.",
            ),
        )

    test_cases = (
        FormulaTestCase.value(params={"a": -2.0, "b": 1.0, "c_scale": 1.0}, x=-1.1, c=0.0, expected=0.9435655349597691),
        FormulaTestCase.value(
            params={"a": -2.0, "b": 1.0, "c_scale": 1.0}, x=-1.1, c=0.75, expected=0.8776300796023234
        ),
        FormulaTestCase.value(params={"a": 0.0, "b": 4.0, "c_scale": 10.0}, x=1.2, c=0.0, expected=-1.5090169943749474),
        FormulaTestCase.interval_bounds(params={"a": -2.0, "b": 1.0, "c_scale": 1.0}, expected=(-2.0, 1.0)),
        FormulaTestCase.interval_bounds(params={"a": 0.0, "b": 4.0, "c_scale": 10.0}, expected=(0.0, 4.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LiEtAl2026Example1Presentation(FormulaPresentation, formula=LiEtAl2026Example1):
    """This class declares what a reader sees of `LiEtAl2026Example1`."""

    param_presentations = (
        ParamPresentation("a", latex_symbol="a"),
        ParamPresentation("b", latex_symbol="b"),
        ParamPresentation("c_scale", latex_symbol="s"),
    )
    location_in_publication = "Example 1"
    definitions = ((r"\tmp{u}", r"\x - \param{c_scale} \c"),)
    expression = r"\cos{\left(0.5 \pi \tmp{u} \right)} - \tmp{u}"
    interval = r"[\param{a}, \param{b}]"
    summary = "A function with 1 simple root and local extrema whose values are all at least 0.78 away from 0."
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=lambda c_scale: c_scale)
