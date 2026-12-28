"""This formula is the line ``x - c`` times the exponential ``exp(s*x)``."""

import math

from sunnbear._core.problems.core import (
    Formula,
    FormulaTestCase,
    ParamAxis,
    ParamConditionsEnum,
    ParamNotation,
    ParamProductGrid,
    ParamRecipe,
    ParamTupleValidity,
)
from sunnbear._core.problems.presentation import FormulaPresentation, OtherEffectOfC, ParamPresentation
from sunnbear._core.utils.math_functions import HIGHEST_N_DECADES_OF_FUNCTION_VALUES


class LineTimesExponentialParamConditions(ParamConditionsEnum):
    """`LineTimesExponentialParamConditions` holds the conditions on the parameters of `LineTimesExponential`."""

    S_IS_POSITIVE_AND_FUNCTION_VALUE_RATIOS_ARE_IN_FLOAT_RANGE = (
        r"$0 < \param{s} \le 300$, so that the ratio of 2 function values neither underflows nor overflows"
    )


class LineTimesExponential(Formula):
    """`LineTimesExponential` is ``(x - c)*exp(s*x)`` on ``[-1, 1]``.

    ``s`` is the steepness of the exponential: at ``c = 0``, the values of f at the 2 bounds differ in size by the
    factor ``exp(2*s)``. At a tiny ``s``, f is almost a straight line; at a large one, it spans many orders of magnitude
    over the interval.

    A negative ``s`` would give the mirror image, with x, c and f negated, so ``s`` is positive.

    The factor is always positive, so f changes sign only at its root ``x = c``.

    ``c`` shifts the line along x, and leaves the exponential in place.
    """

    number = (3, 2, 1, 4)
    name = "Line times exponential"
    stable_id = "hrke4rba"
    param_names = ("s",)
    param_conditions = (LineTimesExponentialParamConditions,)

    @staticmethod
    def parametrized_fun(x: float, c: float, s: float) -> float:
        """Evaluate the line times the exponential."""
        return (x - c) * math.exp(s * x)

    def interval_bounds(self, s: float) -> tuple[float, float]:
        """Return the interval ``[-1, 1]``."""
        return (-1.0, 1.0)

    def recipes(self) -> tuple[ParamRecipe, ...]:
        """Return the recipes of ``s``: nearly a line, weak growth and strong growth.

        The recipe of nearly a line takes fine steps, because the evaluation counts of its test problems rise over a
        range of ``s`` only a few tenths of a decade wide. ``s`` stops at 10^2, because at a larger ``s`` the
        test problems hardly get harder.
        """
        return (
            ParamProductGrid(
                axes=(ParamAxis("s", -10.0, -8.0, 0.02, ParamNotation.POW10),),
                summary="Almost exactly a straight line, which gives the easiest test problems of this formula.",
            ),
            ParamProductGrid(
                axes=(ParamAxis("s", -8.0, 0.0, 0.1, ParamNotation.POW10),),
                summary=(
                    "From almost a straight line to a clearly curved function. The difficulty rises with the curvature."
                ),
            ),
            ParamProductGrid(
                axes=(ParamAxis("s", 0.0, 2.0, 0.01, ParamNotation.POW10),),
                summary=(
                    "Moderate to extremely strong growth, up to many orders of magnitude over the interval. The "
                    "difficulty levels off toward the strongest growth."
                ),
            ),
        )

    def check_param_tuple_validity(self, s: float) -> ParamTupleValidity:
        """Check the conditions in `param_conditions`."""
        conditions = LineTimesExponentialParamConditions
        # The limit of ``s`` comes from `HIGHEST_N_DECADES_OF_FUNCTION_VALUES`, as for f's factor ``exp(g)`` with
        # ``g = s*x``, which lies between ``-s`` and ``s`` on the interval.
        if not 0.0 < s <= HIGHEST_N_DECADES_OF_FUNCTION_VALUES:
            return ParamTupleValidity.new_invalid(conditions.S_IS_POSITIVE_AND_FUNCTION_VALUE_RATIOS_ARE_IN_FLOAT_RANGE)
        else:
            return ParamTupleValidity.new_valid()

    test_cases = (
        FormulaTestCase.value(params={"s": 2.0}, x=1.0, c=0.0, expected=math.exp(2.0), rtol=1e-14),
        FormulaTestCase.value(params={"s": 2.0}, x=-1.0, c=0.0, expected=-math.exp(-2.0), rtol=1e-14),
        # c shifts the line, and leaves the exponential in place
        FormulaTestCase.value(params={"s": 2.0}, x=0.5, c=0.25, expected=0.25 * math.exp(1.0), rtol=1e-14),
        FormulaTestCase.value(params={"s": 2.0}, x=0.25, c=0.25, expected=0.0),  # x is the root
        FormulaTestCase.invalid(params={"s": 0.0}),
        FormulaTestCase.invalid(params={"s": -1.0}),
        FormulaTestCase.invalid(params={"s": 400.0}),
        FormulaTestCase.interval_bounds(params={"s": 2.0}, expected=(-1.0, 1.0)),
    )


# ==================================================================================================
#  Presentation
# ==================================================================================================
class LineTimesExponentialPresentation(FormulaPresentation, formula=LineTimesExponential):
    """This class declares what a reader sees of `LineTimesExponential`."""

    param_presentations = (
        ParamPresentation(
            "s",
            latex_symbol="s",
            meaning=(
                r"The steepness of the exponential: at $\c = 0$, the values of $f$ at the 2 bounds differ in size by "
                r"the factor $\exp(2 \param{s})$."
            ),
        ),
    )
    expression = r"(\x - \c) \exp(\param{s} \x)"
    interval = "[-1, 1]"
    summary = (
        "A straight line times an exponential: almost a straight line at a small steepness, and many orders of "
        "magnitude between the 2 bounds at a large one."
    )
    notes = (
        r"The exponential is always positive, so $f$ changes sign only at its root $\x = \c$.",
        r'The formula is loosely related to the formula "Lambert W equation": with $v = \param{s} (\x - \c)$, $f$ '
        r"equals $\frac{\exp(\param{s} \c)}{\param{s}} \, v \exp(v)$, the left-hand side of the Lambert W equation. At "
        r"$\param{s} = 1$ and $\c = 0$, $f$ equals that formula with its parameters $d = 1$ and $b = 1$.",
    )
    effect_of_c = OtherEffectOfC(sentence="Shifts the line along the x-axis, and leaves the exponential in place.")
