"""This formula is the split slope of ``g = x - c``: a line whose slope changes at its root."""

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
)
from sunnbear._core.problems.presentation import FormulaPresentation, ParamPresentation, ShiftsXOrY


class SplitSlopeLinear(Formula):
    """`SplitSlopeLinear` is ``(1 + w)*g`` for a positive ``g`` and ``g`` otherwise, with ``g = x - c``, on ``[-1, 1]``.

    The function is a line that bends at its root ``x = c``: its slope is ``1 + w`` right of the root and 1 left of it.

    ``w`` is the excess slope, any value above 0. A line with slopes ``s1`` right and ``s2`` left of its root is ``s2``
    times this function at ``w = s1/s2 - 1``, so 1 parameter gives every split slope up to a constant factor.

    At a small ``w`` the function is nearly a straight line; at a large ``w`` its left side is nearly flat compared with
    its right side.

    ``c`` shifts x, so the root lies at ``x = c``.
    """

    number = (3, 1, 1, 1)
    name = "Split slope - linear"
    param_names = ("w",)

    @staticmethod
    def parametrized_fun(x: float, c: float, w: float) -> float:
        """Evaluate the split slope of ``g = x - c``."""
        g = x - c
        if g > 0.0:
            return (1.0 + w) * g
        else:
            return g

    def interval_bounds(self, w: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipe of ``w`` from 10^-10 to 10^10.

        Below 10^-10, the function is linear, within float64's precision, at more than
        `MAX_SHARE_OF_C_VALUES_WITH_LINEAR_F` of the values of ``c`` that candidate validation tests, so validation
        rejects it.

        Above 10^8, the core solver configs' evaluation counts barely change; the sweep goes on to 10^10, so that it
        reaches as many decades above 1 as below it.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("w", -10.0, 10.0, 0.1, ParamNotation.POW10),),
                summary=(
                    r"The sweep of $\param{w}$ from $10^{-10}$, the smallest excess slope at which the function is not "
                    r"too close to a straight line, to $10^{10}$, as many decades above 1 as the start lies below it."
                ),
            ),
        )

    def is_param_tuple_valid(self, w: float) -> bool:
        """Check the parameter conditions listed in the presentation's `param_conditions`."""
        return w > 0.0

    test_cases = (
        FormulaTestCase.value(params={"w": 1.0}, x=0.5, c=0.0, expected=1.0),  # right of the root, slope 2
        FormulaTestCase.value(params={"w": 1.0}, x=-0.5, c=0.0, expected=-0.5),  # left of the root, slope 1
        FormulaTestCase.value(params={"w": 3.0}, x=0.5, c=0.25, expected=1.0),  # c moves the root to x = c
        FormulaTestCase.value(params={"w": 3.0}, x=0.25, c=0.25, expected=0.0),  # the root
        FormulaTestCase.invalid(params={"w": 0.0}),
        FormulaTestCase.invalid(params={"w": -0.5}),
        FormulaTestCase.interval_bounds(params={"w": 1.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class SplitSlopeLinearPresentation(FormulaPresentation, formula=SplitSlopeLinear):
    """This class declares what a reader sees of `SplitSlopeLinear`."""

    param_presentations = (
        ParamPresentation(
            "w",
            latex_symbol="w",
            meaning=r"The excess slope right of the root: the slope is $1 + \param{w}$ there, and 1 left of it.",
        ),
    )
    definitions = ((r"\tmp{g}", r"\x - \c"),)
    expression = (
        r"\begin{cases} "
        r"(1 + \param{w}) \, \tmp{g} & \text{if } \tmp{g} > 0 \\ "
        r"\tmp{g} & \text{otherwise} "
        r"\end{cases}"
    )
    interval = "[-1, 1]"
    summary = "A line that bends at its root, with a steeper slope right of the root than left of it."
    notes = (
        r"A steeper slope left of the root gives the mirror image, with $\x$, $f$ and $\c$ negated, so "
        r"$\param{w}$ is positive.",
    )
    param_conditions = (r"$\param{w} > 0$",)
    effect_of_c = ShiftsXOrY(x_shift_per_unit_of_c=1.0)
